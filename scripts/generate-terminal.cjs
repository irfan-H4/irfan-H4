'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const root = path.resolve(__dirname, '..');
const config = require('../config/terminal.json');
const engine = path.resolve(process.env.ENGINE_DIR, 'dist/src');
const {TerminalGeneratorEngine} = require(engine + '/services/TerminalGeneratorEngine');
const {TerminalService} = require(engine + '/services/TerminalService');

function api(endpoint, ...args) {
  return JSON.parse(execFileSync('gh', ['api', '--hostname', 'github.com', endpoint, ...args], {encoding:'utf8', maxBuffer:32e6}));
}
function count(value) {
  assert(Number.isSafeInteger(value) && value >= 0, 'Missing or invalid GitHub count');
  return value;
}
function authored(kind) {
  const response = api('search/issues', '--method','GET','-f','q=author:'+config.target+' is:public is:'+kind,'-f','per_page=1');
  assert.equal(response.incomplete_results,false);
  return count(response.total_count);
}
function accountAge(date) {
  const start = new Date(date), now = new Date();
  for(const d of [start,now]) d.setUTCHours(0,0,0,0);
  let years = now.getUTCFullYear()-start.getUTCFullYear();
  const anniversary = new Date(start);
  anniversary.setUTCFullYear(now.getUTCFullYear());
  if(anniversary>now) {years--; anniversary.setUTCFullYear(now.getUTCFullYear()-1);}
  return {years:count(years),days:count((now-anniversary)/86400000)};
}
async function main() {
  const user = api('users/'+config.target);
  assert.equal(user.login,config.target);
  const repos = [];
  for(let page=1; ;page++) {
    const batch = api('users/'+user.login+'/repos?type=owner&per_page=100&page='+page);
    repos.push(...batch);
    if(batch.length<100) break;
  }
  assert.equal(repos.length,count(user.public_repos));
  for(const repo of repos) {
    assert.equal(repo.private,false);
  }
  assert.equal(new URL(user.avatar_url).hostname,'avatars.githubusercontent.com');
  const stats = {name:config.intro,
    repoCount:repos.length, gistCount:count(user.public_gists), followersCount:count(user.followers),
    totalStars:repos.reduce((sum,r)=>sum+count(r.stargazers_count),0), prCount:authored('pr'), issueCount:authored('issue'),
    uptime:accountAge(user.created_at)};
  const avatar = new URL(user.avatar_url);
  avatar.searchParams.set('s','256');
  stats.avatarUrl = avatar.href;
  const addCommand = TerminalService.prototype.addCommand;
  TerminalService.prototype.addCommand = function(...args) {
    if (this.getElapsedTime() > 0) this.record('\r\n');
    return addCommand.apply(this, args);
  };
  const originalRender = TerminalService.prototype.render;
  TerminalService.prototype.render = function() {
    this.wait(6);
    return originalRender.call(this);
  };
  let svg = await TerminalGeneratorEngine.generateSvgString(user.login,undefined,{...config,providedStats:stats});
  assert(svg.includes('class="avatarPhotoReveal" href="data:image/'),'Avatar unavailable');
  assert(svg.includes('</svg>'));
  const output = path.join(root,'assets/terminal.svg');
  const tmp = output+'.tmp';
  fs.writeFileSync(tmp,svg);
  execFileSync('python3',[path.join(__dirname,'finish-terminal.py'),tmp]);
  fs.renameSync(tmp,output);
  console.log(JSON.stringify({...stats,avatarUrl:user.avatar_url},null,2));
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
