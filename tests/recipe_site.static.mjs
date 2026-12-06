import assert from 'node:assert/strict';
import { readFileSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
const root=path.resolve(process.argv[2]);
const data=JSON.parse(readFileSync(path.join(root,'data/recipes.json'),'utf8'));
assert.equal(data.recipes.length,Number(process.argv[3]||940));
assert.equal(new Set(data.recipes.map(r=>r.id)).size,data.recipes.length);
assert.equal(data.categories.reduce((sum,c)=>sum+c.count,0),data.recipes.length);
const fields=new Set(['id','title','description','category','channel','ingredients','steps','image','minutes','servings','warning','video','pdf']);
for(const recipe of data.recipes){
  assert.ok(recipe.title&&Array.isArray(recipe.ingredients)&&Array.isArray(recipe.steps));
  assert.ok(Object.keys(recipe).every(k=>fields.has(k)),'Unapproved source field exported');
  if(recipe.image){const image=path.resolve(root,recipe.image);assert.ok(image.startsWith(root+path.sep)&&existsSync(image));assert.ok(statSync(image).size<25*1024*1024);}
  for(const key of ['pdf','video'])if(recipe[key]){const u=new URL(recipe[key]);assert.equal(u.protocol,'https:');assert.ok(!u.username&&!u.password);assert.ok(['nextcloud.csc-ua.tech','www.youtube.com','youtube.com','youtu.be'].includes(u.hostname));}
}
const source=readFileSync(path.join(root,'app.js'),'utf8');
const functionSource=source.split('\n\nconst $')[0].replace('export function','function');const scope={};vm.runInNewContext(functionSource+';this.fn=normalizeQuery',scope);
for(const[input,expected]of[[null,''],[undefined,''],[0,'0'],['  М’ЯСНИЙ  РУЛЕТ  ',"м'ясний рулет"],['цукор, борошно','цукор, борошно'],['ＡＢＣ','abc'],['аʼб’в',"а'б'в"],['Кава\u2003з\u2002пробілами','кава з пробілами']])assert.equal(scope.fn(input),expected);
assert.ok(!source.includes('innerHTML'),'Recipe values must be rendered with textContent');
assert.ok(existsSync(path.join(root,'assets/DejaVuSans.ttf')));
console.log(JSON.stringify({passed:true,recipes:data.recipes.length,categories:data.categories.length,search_cases:8,source_fields_allowlisted:true,all_image_assets_present:true}));
