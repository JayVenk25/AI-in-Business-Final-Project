const assert=require('assert'),fs=require('fs'),localStorage={},nodes={}
function el(){return {value:'',selectedIndex:0,replaceChildren(){this.children=[]},append(...items){this.children=(this.children||[]).concat(items)},setAttribute(){},classList:{toggle(){}},showModal(){}}}
const html=fs.readFileSync('index.html','utf8')
const document={createElement:el,getElementById:id=>html.includes('id='+id)?nodes[id]??=el():null,querySelector:()=>nodes.form??=el()}
eval(fs.readFileSync('app.js','utf8')+`
assert.equal(visible.length,0)
for(let r of recipes){
pantry=[...r.keys];render()
assert(visible.some(x=>x.id===r.id),r.name)
for(let k of r.keys){
pantry=r.keys.filter(x=>x!==k);render()
assert(!visible.some(x=>x.id===r.id))
}}
pantry=[];$('entry').value='Chicken breast, broccoli and rice, paprika'
nodes.form.onsubmit({preventDefault(){}})
assert(visible[0].keys.includes('chicken'))
assert(!visible[0].keys.includes('paprika'))
saveCard(0);$('saved').onclick();assert(visible.length);toggle(pantry,'chicken');assert.equal(visible.length,0)
$('find').onclick();toggle(pantry,'chicken');toggle(diet,'Vegan');assert(!visible.some(r=>r.keys.includes('chicken')))
diet=[]
for(let x of ['potato, cheese, onions','eggs, milk, flour','salmon, potatoes','eggs, garlic, rice, green onions, oil','pasta, tomatoes, basil','banana, oats','ground beef, tortilla, cheese']){
pantry=[];$('entry').value=x;nodes.form.onsubmit({preventDefault(){}})
assert(visible.length,x);assert(visible.every(r=>r.keys.every(k=>pantry.includes(k))))
openRecipe(0);console.log(x,visible[0].name)}
globalThis.LanguageModel={availability:async()=>'available',create:async()=>({prompt:async()=>JSON.stringify({ingredients:['ground beef','tortilla'],style:'Toast'}),destroy(){}})}
$('generate').onclick().then(async()=>{
assert(visible.some(r=>r.ai))
for(const [d,items] of Object.entries({'Peanut-free':['peanuts','peanut butter','oil'],'Tree nut-free':nuts,'Soy-free':['edamame','tofu'],'Sesame-free':['sesame seeds','tahini'],'Fish-free':['salmon'],'Shellfish-free':shellfish,'Wheat-free':['bread','flour'],'Pork-free':['bacon','ham']})){
diet=[d];pantry=['banana','rice',...items];render()
assert(items.every(k=>!allowed(k)),d)
assert(visible.every(r=>r.keys.every(k=>!items.includes(k))))}
pantry=['banana','almonds','peanut butter'];diet=['Peanut-free','Tree nut-free'];render()
assert(visible.every(r=>r.keys.length===1&&r.keys[0]==='banana'))
assert(!html.includes('askForm'))
assert.deepEqual(filteredOut(),['almonds','peanut butter'])
console.log('Restrictions passed')
diet=[];pantry=['eggs','spinach','rice'];chooseDevice('Microwave')
assert.deepEqual(kitchen,['Microwave'])
assert(visible.some(r=>r.steps.join(' ').includes('microwave')))
assert(visible.every(r=>!/(skillet|oven|air fry|stovetop)/i.test(r.steps.join(' '))))
let n=visible.findIndex(r=>r.generated);saveCard(n);let saved=visible[n].id
chooseDevice('No cooking');assert(!visible.some(r=>r.id===saved))
chooseDevice('Oven');$('saved').onclick()
assert(visible.some(r=>r.id===saved&&r.device==='Oven'&&r.steps.join(' ').includes('Bake')))
$('find').onclick();chooseDevice('Any')
for(const [device,items,word] of [
 ['Blender',['banana','milk'],'blend'],['Rice cooker',['rice','water'],'rice cooker'],
 ['Air fryer',['potatoes'],'air fry'],['Toaster',['bread','avocado'],'toaster'],
 ['Microwave',['eggs'],'microwave'],['Oven',['chicken'],'bake'],['Stovetop',['eggs'],'nonstick pan']]){
 kitchen=[device];pantry=items;render()
 assert(visible.some(r=>r.device===device&&r.steps.join(' ').toLowerCase().includes(word)),device)
}
kitchen=[];pantry=['chicken','eggs','avocado','tomatoes'];render()
assert(visible.length&&visible.every(r=>r.device===cold&&!r.keys.includes('eggs')&&!r.keys.includes('chicken')))
for(let mask=0;mask<128;mask++){
 kitchen=devices.filter((_,i)=>mask&(1<<i))
 for(const r of recipes){
 let item=adapt(r);if(!item)continue
 assert(item.device===cold||kitchen.includes(item.device))
 }
}
chooseDevice('Any');assert.equal(localStorage.palKitchen,'null')
console.log('Appliance checks passed')
for(const [name,row] of Object.entries(measures)){
 assert.equal(row.split('|').length,groups[name].split('|').length,name)
}
for(const [k,g] of type)if(g!=='extra')assert(nutrients.has(k),k)
for(const r of recipes){
 assert(nutrition(r)?.every(Number.isFinite),r.name)
 assert(mealTypes(r).length)
 console.log(r.name,nutrition(r))
}
assert.deepEqual(nutrition(recipes[8]),[144,13,1,10])
assert.equal(nutrition(recipes[15])[0],249)
assert.equal(nutrition(recipes[16])[0],257)
diet=[];pantry=['rice','chicken','banana','oats','eggs','tomatoes','avocado','spinach','bread','milk','flour','water']
for(const m of mealNames.slice(1)){
 chooseMeal(m)
 assert(visible.length,m)
 assert(visible.every(r=>mealTypes(r).includes(m)&&safe(r)&&nutrition(r)?.every(Number.isFinite)))
 openRecipe(0);assert($('detail').innerHTML.includes('Estimated nutrition per serving'))
}
chooseMeal('Lunch')
assert(!visible.some(r=>r.name.includes('Pancakes')))
assert(visible.some(r=>r.keys.includes('chicken')))
$('sort').selectedIndex=3;render()
assert(visible.every((r,i)=>!i||nutrition(visible[i-1])[1]>=nutrition(r)[1]))
$('sort').selectedIndex=4;render()
assert(visible.every((r,i)=>!i||nutrition(visible[i-1])[0]<=nutrition(r)[0]))
chooseDevice('No cooking');toggle(diet,'Vegan')
assert(visible.length&&visible.every(r=>r.device===cold&&r.keys.every(allowed)))
favs=[];saveCard(0);$('saved').onclick();assert.equal(visible.length,1)
chooseMeal('Dinner');assert(visible.every(r=>mealTypes(r).includes('Dinner')))
console.log('Meal and nutrition checks passed')

})
`)
