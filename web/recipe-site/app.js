export function normalizeQuery(text) {
  if (text === null || text === undefined) return '';
  let result = String(text);
  result = result.normalize('NFKC');
  result = result.replace(/[\u2019\u02BC]/g, "'");
  result = result.toLowerCase();
  result = result.trim().replace(/\s+/g, ' ');
  return result;
}

const $ = selector => document.querySelector(selector);
const el = (tag, className, text) => { const node=document.createElement(tag);if(className)node.className=className;if(text!==undefined)node.textContent=text;return node; };
const safeURL = value => { try { const u=new URL(value);return u.protocol==='https:'?u.href:null; } catch { return null; } };
const readLocal = (key,fallback) => { try { return JSON.parse(localStorage.getItem(key))??fallback; } catch { return fallback; } };
const writeLocal = (key,value) => { try { localStorage.setItem(key,JSON.stringify(value)); } catch { /* Private browsing may disable persistence. */ } };
let data, recipes=[],category='',query='',favoritesOnly=false,visible=24,lastFocus=null;
const stored=readLocal('recipe-favorites',[]);
let favorites=new Set(Array.isArray(stored)?stored.filter(Number.isInteger):[]);
const dialog=$('#recipe-dialog');

function updateFavoriteButtons() {
  $('#favorite-count').textContent=favorites.size;
  document.querySelectorAll('[data-favorite]').forEach(button=>{ const selected=favorites.has(Number(button.dataset.favorite));button.setAttribute('aria-pressed',String(selected));button.textContent=selected?'♥':'♡';button.setAttribute('aria-label',selected?'Прибрати з обраного':'Додати до обраного'); });
}
function toggleFavorite(id) { favorites.has(id)?favorites.delete(id):favorites.add(id);writeLocal('recipe-favorites',[...favorites]);updateFavoriteButtons();if(favoritesOnly)render(); }
function favoriteButton(id) { const b=el('button','card-favorite');b.type='button';b.dataset.favorite=id;b.addEventListener('click',()=>toggleFavorite(id));return b; }
function renderHero() {
  const recipe=recipes.find(r=>r.id===1031&&r.image)||recipes.find(r=>r.image);
  if(!recipe)return;
  const button=el('button');button.type='button';button.setAttribute('aria-label','Відкрити рецепт: '+recipe.title);
  const img=el('img');img.src=recipe.image;img.alt=recipe.title;img.fetchPriority='high';button.append(img);
  const caption=el('span','hero-caption');caption.append(el('span','',recipe.category),el('strong','',recipe.title));button.append(caption);button.addEventListener('click',()=>openRecipe(recipe.id));$('#hero-visual').replaceChildren(button);
}
function renderCategories() {
  if(!data)return;
  const categories=[['',recipes.length],...data.categories.map(c=>[c.name,c.count])];
  $('#categories').replaceChildren(...categories.map(([name,count])=>{const button=el('button','category',name||'Усі рецепти');button.type='button';button.setAttribute('aria-pressed',String(name===category));button.append(el('span','',count));button.addEventListener('click',()=>{category=name;visible=24;renderCategories();render();});return button;}));
}
function makeCard(recipe) {
  const card=el('article','card');const main=el('button','card-main');main.type='button';main.setAttribute('aria-label','Відкрити рецепт: '+recipe.title);
  const image=el('span','card-image');if(recipe.image){const img=el('img');img.src=recipe.image;img.alt=recipe.title;img.loading='lazy';img.decoding='async';image.append(img);}else{const mark=el('span','no-photo','r');mark.setAttribute('aria-hidden','true');image.append(mark);}
  const text=el('span','card-text');text.append(el('span','card-category',recipe.category),el('h3','',recipe.title));if(recipe.channel)text.append(el('p','card-channel',recipe.channel));main.append(image,text);main.addEventListener('click',()=>openRecipe(recipe.id));card.append(main,favoriteButton(recipe.id));
  const meta=el('div','card-bottom');meta.append(el('span','',recipe.ingredients.length+' інгредієнтів'));if(recipe.minutes)meta.append(el('span','',recipe.minutes+' хв'));card.append(meta);return card;
}
function render() {
  const words=normalizeQuery(query).split(' ').filter(Boolean);
  let filtered=recipes.filter(r=>(!category||r.category===category)&&(!favoritesOnly||favorites.has(r.id))&&words.every(word=>r.search.includes(word)));
  if($('#sort').value==='title')filtered.sort((a,b)=>a.title.localeCompare(b.title,'uk')||b.id-a.id);
  $('#cards').replaceChildren(...filtered.slice(0,visible).map(makeCard));$('#result-count').textContent=filtered.length+' рецептів';$('#empty').hidden=filtered.length!==0;
  $('#empty-message').textContent=favoritesOnly&&!favorites.size?'Натисніть сердечко біля рецепта, щоб зберегти його тут.':'Спробуйте іншу назву або інгредієнт.';
  $('#load-more').hidden=filtered.length<=visible;$('#clear-search').hidden=!query;$('#catalog-title').textContent=favoritesOnly?'Ваші улюблені рецепти':'Що приготуємо сьогодні?';$('#all-nav').classList.toggle('active',!favoritesOnly);$('#favorites-nav').classList.toggle('active',favoritesOnly);updateFavoriteButtons();
}
function link(label,url,className) { const href=safeURL(url);if(!href)return null;const a=el('a',className,label);a.href=href;a.target='_blank';a.rel='noopener noreferrer';return a; }
function openRecipe(id,updateHash=true) {
  const recipe=recipes.find(r=>r.id===Number(id));if(!recipe)return;
  lastFocus=document.activeElement;
  const article=$('#recipe-content');const body=el('div','recipe-body');const nodes=[];
  if(recipe.image){const img=el('img','recipe-cover');img.src=recipe.image;img.alt=recipe.title;nodes.push(img);}
  body.append(el('span','eyebrow',recipe.category));const title=el('h2','',recipe.title);title.id='recipe-title';body.append(title);
  const meta=el('div','recipe-meta');if(recipe.channel)meta.append(el('span','','Автор: '+recipe.channel));if(recipe.minutes)meta.append(el('span','','Приготування: '+recipe.minutes+' хв'));if(recipe.servings)meta.append(el('span','','Порцій: '+recipe.servings));body.append(meta);
  const actions=el('div','recipe-actions');const pdf=link('PDF для друку',recipe.pdf,'primary');if(pdf)actions.append(pdf);const video=link('Дивитися на YouTube',recipe.video,'');if(video)actions.append(video);
  const favorite=el('button','',favorites.has(recipe.id)?'♥ Збережено':'♡ В обране');favorite.type='button';favorite.setAttribute('aria-pressed',String(favorites.has(recipe.id)));favorite.addEventListener('click',()=>{toggleFavorite(recipe.id);favorite.textContent=favorites.has(recipe.id)?'♥ Збережено':'♡ В обране';favorite.setAttribute('aria-pressed',String(favorites.has(recipe.id)));});actions.append(favorite);
  const print=el('button','','Друкувати сторінку');print.type='button';print.addEventListener('click',()=>window.print());actions.append(print);body.append(actions);
  if(recipe.warning)body.append(el('p','source-gap',recipe.warning));
  if(recipe.description)body.append(el('p','recipe-description',recipe.description));
  body.append(el('h3','','Інгредієнти'));const list=el('ul','ingredient-list');let component='';
  for(const ingredient of recipe.ingredients){if(ingredient.component&&ingredient.component!==component)list.append(el('li','ingredient-component',ingredient.component));component=ingredient.component||'';const row=el('li');row.append(el('span','',ingredient.name+(ingredient.notes?' ('+ingredient.notes+')':'')),el('span','ingredient-amount',ingredient.amount));list.append(row);}body.append(list);
  if(!recipe.ingredients.length)body.append(el('p','source-gap','Інгредієнти не вказані в збереженому рецепті.'));
  body.append(el('h3','','Приготування'));const steps=el('ol','steps');for(const text of recipe.steps)steps.append(el('li','',text));body.append(steps);if(!recipe.steps.length)body.append(el('p','source-gap','Спосіб приготування потребує звірки з оригіналом.'));nodes.push(body);article.replaceChildren(...nodes);
  if(!dialog.open)dialog.showModal();dialog.scrollTop=0;document.body.classList.add('no-scroll');if(updateHash)history.pushState(null,'','#recipe-'+recipe.id);
}
function closeRecipe() { if(dialog.open)dialog.close();document.body.classList.remove('no-scroll');lastFocus?.focus(); }
function handleHash() { const match=location.hash.match(/^#recipe-(\d+)$/);if(match)openRecipe(Number(match[1]),false);else closeRecipe(); }
function renderBooks() { $('#book-grid').replaceChildren(...data.categories.map(category=>{const a=link('',category.book,'book');if(!a)return el('span');a.append(el('strong','',category.name),el('span','',category.count+' рецептів · Nextcloud'));return a;})); }
async function load() { $('#load-error').hidden=true;try{const response=await fetch('./data/recipes.json');if(!response.ok)throw Error('Unavailable');data=await response.json();recipes=data.recipes.map(r=>({...r,search:normalizeQuery([r.title,r.channel,...r.ingredients.map(i=>i.name+' '+i.notes)].join(' '))}));$('#collection-count').textContent=recipes.length+' рецептів · '+data.categories.length+' категорій · ваша колекція';$('#updated').textContent='Оновлено '+new Date(data.updated+'T12:00:00Z').toLocaleDateString('uk-UA');renderHero();renderCategories();renderBooks();render();handleHash();}catch{ $('#load-error').hidden=false;$('#collection-count').textContent='Ваша колекція рецептів'; } }
$('#search').addEventListener('input',event=>{query=event.target.value;visible=24;render();});$('#clear-search').addEventListener('click',()=>{query='';$('#search').value='';visible=24;render();$('#search').focus();});$('#sort').addEventListener('change',()=>{visible=24;render();});$('#load-more').addEventListener('click',()=>{visible+=24;render();});
$('#favorites-nav').addEventListener('click',()=>{favoritesOnly=true;visible=24;render();$('#catalog').scrollIntoView();});$('#all-nav').addEventListener('click',()=>{favoritesOnly=false;visible=24;render();$('#catalog').scrollIntoView();});$('#books-nav').addEventListener('click',()=>$('#books').scrollIntoView());
$('#reset').addEventListener('click',()=>{category='';query='';favoritesOnly=false;visible=24;$('#search').value='';renderCategories();render();});$('#retry').addEventListener('click',load);
const large=readLocal('recipe-large-type',false)===true;document.documentElement.classList.toggle('large-type',large);$('#font-toggle').setAttribute('aria-pressed',String(large));$('#font-toggle').addEventListener('click',()=>{const selected=document.documentElement.classList.toggle('large-type');$('#font-toggle').setAttribute('aria-pressed',String(selected));writeLocal('recipe-large-type',selected);});
$('#close-dialog').addEventListener('click',()=>{closeRecipe();if(location.hash.startsWith('#recipe-'))history.replaceState(null,'',location.pathname+location.search);});dialog.addEventListener('cancel',event=>{event.preventDefault();$('#close-dialog').click();});dialog.addEventListener('click',event=>{if(event.target===dialog){const box=dialog.getBoundingClientRect();if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)$('#close-dialog').click();}});window.addEventListener('popstate',handleHash);
load();
