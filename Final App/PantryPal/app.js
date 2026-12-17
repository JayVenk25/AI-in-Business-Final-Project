const recipes=[
['Tomato Basil Farfalle',147309,20,'2 oz egg-free pasta,1 cup tomatoes,6 leaves basil,1 clove garlic,1 tsp oil,1 pinch salt,4 cups water','Boil the pasta in salted water according to the package. Save a splash of cooking water and drain.|Soften minced garlic in oil for 30 seconds. Add halved tomatoes and cook for 5 minutes.|Toss with pasta, cooking water and torn basil.'],
['Golden Egg Fried Rice',151205,15,'1 cup rice,2 eggs,1 clove garlic,2 green onions,1 tsp oil','Use freshly cooked rice or properly chilled cooked rice. Slice the onions and mince the garlic.|Scramble beaten eggs in hot oil until set. Transfer to a plate.|Fry garlic and onions for 30 seconds. Stir in rice and eggs and heat throughout to 165°F.'],
['Avocado Chickpea Bowl',151262,10,'1 cup chickpeas,½ avocado,1 cup spinach,1 cup tomatoes,½ lemon,1 tsp oil,1 pinch salt','Drain and rinse canned chickpeas. Wash the vegetables.|Slice avocado and chop tomatoes. Layer over spinach with chickpeas.|Whisk lemon juice with oil and salt and drizzle over the bowl.'],
['Tomato & Garlic Soup',154759,25,'2 cups tomatoes,2 cloves garlic,½ onion,4 leaves basil,1 tsp oil,1 pinch salt,½ cup water','Dice the onion and soften in oil for 5 minutes. Add chopped garlic.|Add chopped tomatoes, salt and half a cup of water. Simmer for 15 minutes.|Mash until thick and top with basil.'],
['Crispy Egg Toast',152535,8,'1 slice vegan bread,1 egg,1 tsp oil,1 pinch salt','Toast the bread until golden.|Fry the egg in a little oil, flipping once, until white and yolk are firm. Serve over toast with salt.'],
['Garlic Tomato Penne',162199,25,'2 oz egg-free pasta,1 cup tomatoes,2 cloves garlic,2 tbsp parmesan,1 tsp oil,4 cups water','Cook pasta according to the packet and drain.|Sauté minced garlic in oil briefly. Add diced tomatoes and simmer for 12 minutes.|Toss with penne and grated parmesan.'],
['Chicken Rice Bowl',154606,18,'1 cup rice,4 oz chicken,1 cup spinach,½ avocado,1 pinch salt','Start with cooked rice and cooked chicken. Reheat both to 165°F.|Wash spinach and slice avocado.|Layer greens, rice and sliced chicken. Finish with avocado and salt.'],
['Lemon Salmon Salad',151169,20,'4 oz salmon,1 cup spinach,½ lemon,½ avocado,1 tsp oil,1 pinch salt','Sear salmon in oil over medium heat until it reaches 145°F inside, about 4–6 minutes per side.|Wash spinach and slice avocado. Flake the salmon over the greens.|Dress with lemon juice, oil and salt.'],['Soft Scrambled Eggs',0,6,'2 eggs','Beat eggs until smooth.|Pour into a dry nonstick pan over low heat and stir gently until set throughout.'],
['Egg & Rice Skillet',0,8,'1 cup rice,2 eggs','Heat cooked rice in a covered nonstick pan to 165°F.|Stir in beaten eggs and cook until fully set.'],
['Avocado Toast',0,5,'1 slice vegan bread,½ avocado','Toast the bread until crisp.|Mash avocado and spread over toast.'],
['Tomato & Avocado Salad',0,5,'1 cup tomatoes,½ avocado','Slice tomatoes and dice avocado.|Toss until tomato juice coats the avocado.'],
['Chicken & Rice Skillet',0,10,'4 oz chicken,1 cup rice','Shred cooked chicken and combine with cooked rice in a nonstick skillet.|Cover and heat, stirring often until both reach 165°F.'],
['Spinach Omelet',0,8,'2 eggs,1 cup spinach','Wilt spinach in a nonstick pan.|Add beaten eggs. Cover and cook until fully set, then fold.'],
['Tomato Toast',0,6,'1 slice vegan bread,1 tomato','Toast bread until golden.|Grate tomato into a bowl and spoon the pulp onto toast.'],
['Banana Pancakes',0,12,'1 banana,2 eggs','Mash a ripe banana and mix with beaten eggs.|Cook small spoonfuls in a dry nonstick pan over medium-low heat. Flip and cook until centers reach 160°F.'],
['Banana Oat Bites',0,20,'1 banana,½ cup oats','Heat oven to 350°F. Mash banana and mix with rolled oats.|Shape four rounds on parchment and bake 15 minutes until firm.'],
['Chickpea Toast',0,6,'½ cup chickpeas,1 slice vegan bread','Drain cooked chickpeas, keeping a little of their liquid.|Mash with reserved liquid. Toast bread and spread the mash on top.']

].map(([name,img,time,list,steps],id)=>({name,img,time,list:list.split(','),steps:steps.split('|'),id}))
const options=['Vegetarian','Vegan','Gluten-free','Dairy-free','Egg-free','Peanut-free','Tree nut-free','Soy-free','Sesame-free','Fish-free','Shellfish-free','Wheat-free','Pork-free']
const nuts='almonds|walnuts|cashews|pecans|pistachios|hazelnuts|brazil nuts|pine nuts|macadamias|almond butter|cashew butter|almond milk|walnut oil'.split('|')
const vocab='tomatoes,pasta,rice,eggs,spinach,garlic,avocado,chicken,basil,bread,chickpeas,green onions,onion,lemon,parmesan,salmon,water,salt,oil,banana,oats'.split(',')
const key=s=>s.trim().toLowerCase().replace(/^(tomato|cherry tomatoes)$/,'tomatoes').replace(/^egg$/,'eggs').replace(/^(penne|farfalle|spaghetti)$/,'pasta').replace(/^(cooked |white |brown )rice$/,'rice').replace(/^chickpea$/,'chickpeas').replace(/^avocados$/,'avocado').replace(/^bananas$/,'banana').replace(/^(olive|vegetable|canola) oil$/,'oil').replace(/^green onion$/,'green onions').replace(/^vegan bread$/,'bread').replace(/^egg-free pasta$/,'pasta').replace(/^cooked chicken$/,'chicken')
recipes.forEach(r=>r.keys=r.list.map(s=>vocab.find(x=>key(s.split(' ').slice(-1)[0])===x||s.endsWith(' '+x))))
const $=id=>document.getElementById(id)
let [pantry,diet,favs]=JSON.parse(localStorage.pantryPal||'[[],[],[]]'),savedOnly=false
function toggle(arr,v){if(arr!==favs){aiRecipe=null;variation=0;$('status').textContent=''}arr.includes(v)?arr.splice(arr.indexOf(v),1):arr.push(v);render()}
function chips(id,values,arr,suffix=''){
$(id).replaceChildren(...values.map(v=>{let b=document.createElement('button');b.textContent=v+suffix;b.onclick=()=>toggle(arr,v);if(id==='diets'){b.classList.toggle('active',arr.includes(v));b.setAttribute('aria-pressed',arr.includes(v))}return b}))
}
$('foods').innerHTML=vocab.map(x=>'<option>'+x+'</option>').join('')
document.querySelector('form').onsubmit=e=>{e.preventDefault();for(let x of $('entry').value.split(',').map(key))if(x&&!pantry.includes(x))pantry.push(x);$('entry').value='';render()}
$('clear').onclick=()=>{pantry=[];aiRecipe=null;variation=0;$('status').textContent='';render()}
$('find').onclick=()=>{savedOnly=false;render()}
$('saved').onclick=()=>{savedOnly=true;render()}
$('sort').onchange=render
// A small multinomial Naive Bayes model learns cooking styles from ingredient groups.
const groups={
 grain:'rice|pasta|quinoa|noodles|couscous|orzo|barley|macaroni|ramen',
 tuber:'potatoes|sweet potatoes|squash|beets',
 veg:'broccoli|carrots|peppers|zucchini|spinach|mushrooms|asparagus|kale|corn|peas|green beans|cabbage|cauliflower|eggplant|brussels sprouts|celery|frozen vegetables',
 fresh:'tomatoes|avocado|cucumber|lettuce|arugula|radishes|olives|pickles',
 flavor:'garlic|onion|green onions|basil|lemon|lime|ginger|cilantro|parsley|jalapeno',
 meat:'chicken|beef|ground beef|turkey|ground turkey|sausage|pork|steak|bacon|ham|ground chicken',
 fish:'salmon|shrimp|fish|cod|tilapia|tuna',
 plant:'chickpeas|beans|black beans|kidney beans|lentils|tofu|edamame|pinto beans|white beans',
 egg:'eggs', dairy:'cheese|cheddar|mozzarella|parmesan|feta|cream cheese|goat cheese',
 toast:'bread|tortilla|bagel|pita|wrap',
 fruit:'banana|apple|blueberries|strawberries|mango|peach|grapes|pineapple|orange|pear|raspberries|berries|watermelon',
 creamy:'yogurt|greek yogurt|cottage cheese', crunch:'oats|granola|almonds|walnuts|peanuts|peanut butter|honey',
 extra:'milk|flour|butter|oil|sugar|water|salt|pepper|paprika|cinnamon|cumin|oregano|garlic powder|chili powder'
}
groups.crunch+='|cashews|pecans|pistachios|hazelnuts|brazil nuts|pine nuts|macadamias|almond butter|cashew butter|sesame seeds'
groups.fish+='|crab|lobster|scallops|prawns|mussels|clams'
groups.extra+='|almond milk|soy milk|soy sauce|sesame oil|peanut oil|walnut oil|tahini'
const type=new Map()
for(const [g,str] of Object.entries(groups))for(const food of str.split('|'))type.set(food,g)
vocab.splice(0,vocab.length,...new Set([...vocab,...type.keys()]))
const aliases={peanut:'peanuts',almond:'almonds',walnut:'walnuts',cashew:'cashews',pecan:'pecans',pistachio:'pistachios',hazelnut:'hazelnuts',sesame:'sesame seeds',prawn:'prawns','chicken breast':'chicken','chicken breasts':'chicken','chicken thighs':'chicken','bell pepper':'peppers','bell peppers':'peppers','red bell pepper':'peppers','green pepper':'peppers','red onion':'onion','sweet potato':'sweet potatoes',potato:'potatoes',carrot:'carrots',mushroom:'mushrooms',tortillas:'tortilla','cheddar cheese':'cheddar','mozzarella cheese':'mozzarella','minced beef':'ground beef','white bread':'bread','canned tuna':'tuna',scallions:'green onions',onions:'onion',noodle:'noodles','rolled oats':'oats','greek yoghurt':'greek yogurt',yoghurt:'yogurt','chilli':'jalapeno','all-purpose flour':'flour'}
const normalize=x=>{let t=key(x.replace(/^\s*\d+\s+/,'').replace(/\s+/g,' '));return Object.hasOwn(aliases,t)?aliases[t]:!type.has(t)&&t.endsWith('s')&&type.has(t.slice(0,-1))?t.slice(0,-1):t}
$('foods').innerHTML=vocab.map(x=>'<option>'+x+'</option>').join('')
document.querySelector('form').onsubmit=e=>{e.preventDefault();aiRecipe=null;variation=0;$('status').textContent='';for(let x of $('entry').value.split(/[,;\n]|\s+and\s+/i).map(normalize))if(x&&!pantry.includes(x))pantry.push(x);$('entry').value='';savedOnly=false;render()}
const training={
 'Skillet':['veg veg meat flavor','grain egg veg','meat tuber veg','plant grain flavor','egg dairy meat','fish veg flavor','veg egg dairy'],
 'Bowl':['grain plant fresh','grain fish veg','grain meat flavor','tuber plant dairy','grain egg fresh','veg plant veg','grain veg meat'],
 'Salad':['fresh fresh dairy','plant fresh flavor','veg fresh fish','fresh meat veg','grain fresh plant','fresh fresh flavor'],
 'Toast':['toast egg dairy','toast fresh meat','toast veg dairy','toast fruit crunch','toast fresh plant'],
 'Fruit Bowl':['fruit fruit creamy','creamy crunch fruit','fruit crunch','fruit fruit fruit']
}
const styles=Object.entries(training).map(([name,examples])=>{
 let words=examples.join(' ').split(' ')
 return {name,score:foods=>foods.reduce((v,k)=>v+Math.log((1+words.filter(w=>w===type.get(k)).length)/(words.length+Object.keys(groups).length)),Math.log(examples.length))}})
const has=g=>k=>g.split(' ').includes(type.get(k))
const shellfish=['shrimp','crab','lobster','scallops','prawns','mussels','clams']
const wheat=['pasta','noodles','couscous','macaroni','ramen','orzo','flour','soy sauce']
function allowed(k){
return type.has(k)&&!diet.some(d=>({
Vegetarian:has('meat fish')(k)||['parmesan','ramen'].includes(k),
Vegan:has('meat fish dairy egg creamy')(k)||['milk','butter','honey','ramen'].includes(k),
'Gluten-free':wheat.includes(k)||has('toast')(k)||'pasta noodles couscous barley macaroni ramen orzo flour oats granola sausage'.split(' ').includes(k),
'Dairy-free':has('dairy creamy')(k)||['milk','butter'].includes(k),'Egg-free':['eggs','noodles','ramen'].includes(k),
'Peanut-free':['peanuts','peanut butter','peanut oil','granola','oil'].includes(k),
'Tree nut-free':nuts.includes(k)||['oil','granola'].includes(k),
'Soy-free':['tofu','edamame','soy milk','soy sauce','oil'].includes(k),
'Sesame-free':['sesame seeds','sesame oil','tahini','oil','bagel'].includes(k),
'Fish-free':has('fish')(k)&&!shellfish.includes(k),
'Shellfish-free':shellfish.includes(k),
'Wheat-free':has('toast')(k)||wheat.includes(k),
'Pork-free':['pork','ham','bacon','sausage'].includes(k)
})[d])}
for(let r of recipes){
r.list=r.list.filter((_,i)=>r.keys[i]!=='salt');r.keys=r.keys.filter(k=>k!=='salt')
r.steps=r.steps.map(s=>s.replace('salted water','water').replace('oil and salt','oil').replace('tomatoes, salt and','tomatoes and').replace(' with salt','').replace('avocado and salt','avocado'))
}
const quantities={grain:'1 cup cooked',tuber:'1 cup',veg:'½ cup',fresh:'½ cup',meat:'4 oz',fish:'4 oz',plant:'½ cup cooked',egg:'2',dairy:'2 tbsp',toast:'1 serving',fruit:'½ cup',creamy:'½ cup',crunch:'1 tbsp',flavor:'1 tbsp'}
const title=k=>k.replace(/\b\w/g,c=>c.toUpperCase())
const devices=['Stovetop','Microwave','Oven','Air fryer','Toaster','Blender','Rice cooker']
let kitchen=JSON.parse(localStorage.palKitchen||'null')
const canUse=d=>kitchen===null||kitchen.includes(d)
const pick=(...choices)=>choices.find(canUse)
const hot=()=>pick('Stovetop','Microwave','Oven','Air fryer')
const cold='No cooking'
function chooseDevice(d){
 if(d==='Any')kitchen=null
 else if(d===cold)kitchen=[]
 else kitchen=kitchen?.includes(d)?kitchen.filter(x=>x!==d):[...(kitchen||[]),d]
 localStorage.palKitchen=JSON.stringify(kitchen)
 aiRecipe=null;variation=0;$('status').textContent='';render()
}
function showKitchen(){
 $('appliances').replaceChildren(...['Any',...devices,cold].map(d=>{
 let b=document.createElement('button')
 const selected=d==='Any'?kitchen===null:d===cold?kitchen?.length===0:!!kitchen?.includes(d)
 b.textContent=d;b.classList.toggle('active',selected);b.setAttribute('aria-pressed',String(selected));b.onclick=()=>chooseDevice(d);return b
 }))
}
const rawVeg=['spinach','carrots','kale','cabbage','celery','peppers','broccoli','cauliflower','zucchini']
function usableFood(k){
 if(!allowed(k))return false
 if(has('meat fish tuber egg')(k))return !!hot()
 if(has('veg')(k))return !!hot()||rawVeg.includes(k)
 return true
}
const toastMethod={
 Stovetop:'Toast the bread on both sides in a dry skillet over medium heat.',
 Toaster:'Toast plain bread in the toaster before adding toppings.',
 Oven:'Toast the bread on a baking sheet at 375°F for 5–8 minutes, turning once.',
 'Air fryer':'Air fry plain bread at 350°F for 3–5 minutes, turning once.'
}
function adapt(r){
 if(r.id==='smoothie'||r.id==='rice-pot')return canUse(r.device)?r:null
 if(typeof r.id==='string'&&r.id.startsWith('gen:')){
 if(!r.keys.every(usableFood))return null
 return {...compose(r.keys,r.id.split(':')[1]),ai:r.ai}
 }
 if([2,11].includes(r.id))return {...r,device:cold}
 if([10,14,17].includes(r.id)){
 let d=pick('Toaster','Stovetop','Oven','Air fryer')
 return d?{...r,device:d,steps:r.steps.map(s=>s.replace(/Toast (the )?bread until (crisp|golden)\.|Toast bread and spread the mash on top\./,r.id===17?toastMethod[d]+' Spread the mash on top.':toastMethod[d]))}:null
 }
 if(r.id===16){
 if(canUse('Oven'))return {...r,device:'Oven'}
 if(canUse('Air fryer'))return {...r,device:'Air fryer',steps:['Mash the banana with rolled oats and shape into four rounds.','Place in a small air-fryer-safe dish and air fry at 325°F for 10–14 minutes until firm.']}
 return null
 }
 if([6,12].includes(r.id)&&!canUse('Stovetop')&&canUse('Microwave')){
 return {...r,device:'Microwave',name:r.name.replace('Skillet','Bowl'),steps:['Combine cooked chicken and cooked rice in a microwave-safe bowl. Cover loosely.','Microwave in 1-minute bursts, stirring each time. Let stand covered for 2 minutes and verify 165°F throughout.',...(r.id===6?r.steps.slice(1):[])]}
 }
 if(r.id===8&&!canUse('Stovetop')&&canUse('Microwave'))return {...r,device:'Microwave',steps:[eggMicrowave]}
 if(!canUse('Stovetop'))return null
 return {...r,device:'Stovetop',steps:r.id===4?[toastMethod.Stovetop,r.steps[1]]:r.steps}
}
const eggMicrowave='Crack the eggs and beat them in a large microwave-safe bowl. Cover loosely and microwave in 20-second bursts, stirring each time. Let stand covered 2 minutes and check for 160°F throughout.'
function extraRecipes(){
 let out=[]
 if(canUse('Blender')){
 let fruit=pantry.filter(k=>allowed(k)&&has('fruit')(k)).slice(0,2)
 let liquid=['milk','soy milk','almond milk','water'].find(k=>pantry.includes(k)&&allowed(k))
 if(fruit.length&&liquid)out.push({id:'smoothie',device:'Blender',name:title(fruit.join(' & '))+' Smoothie',time:5,keys:[...fruit,liquid],list:[...fruit.map(k=>'½ cup '+k),'½ cup '+liquid],steps:['Wash and chop the fruit. Remove any pits, cores or tough peels.','Pour the liquid into the blender, add the fruit and secure the lid. Blend until smooth.']})
 }
 if(canUse('Rice cooker')&&pantry.includes('rice')&&pantry.includes('water'))out.push({id:'rice-pot',device:'Rice cooker',name:'Steamed Rice',keys:['rice','water'],time:30,list:['⅓ cup dry rice','Water per cooker instructions'],steps:['Place dry rice in the rice cooker. Add water according to the cooker instructions for your rice type and minimum batch size.','Close the lid, select the matching rice cycle and cook until done. Rest covered for 5 minutes and fluff.']})
 return out
}

function compose(keys,style){
const originalStyle=style
let steps=[],time=5
function part(group,fn,t=0){let a=keys.filter(has(group));if(a.length){steps.push(fn(a.join(', ')));time+=t}}
const heat=hot()
const used=new Set()
function use(d){if(d)used.add(d)}
const toast=pick('Toaster','Stovetop','Oven','Air fryer')
if(style==='Skillet'&&(heat!=='Stovetop'||!keys.some(has('egg meat fish tuber veg'))))style='Bowl'
part('grain plant',a=>'Use ready-to-eat, fully cooked '+a+'. Serve freshly cooked or safely chilled. Do not use dry grains or raw beans here.')
part('tuber',a=>{
 use(heat)
 return 'Cut the '+a+' into small cubes. '+({
 Stovetop:'Cook covered in a nonstick skillet over medium-low heat for 20–25 minutes, turning often until tender.',
 Microwave:'Place in a vented microwave-safe dish. Microwave for 4 minutes, stir, then continue in 1-minute bursts until fork-tender.',
 Oven:'Roast on a baking sheet at 425°F for about 25 minutes until tender.',
 'Air fryer':'Air fry at 380°F for 15–20 minutes, shaking halfway, until tender.'
 })[heat]
},heat==='Microwave'?8:25)
part('crunch',a=>'Measure out the '+a+' for topping. Use rolled oats if including oats.')
for(const group of ['meat','fish'])part(group,a=>{
 use(heat)
 let target=group==='meat'?'165°F':'145°F'
 return 'Prepare bite-size portions of '+a+'. '+({
 Stovetop:'Cook in a clean nonstick skillet over medium heat, turning frequently.',
 Microwave:'Arrange evenly in a microwave-safe dish, cover loosely and microwave in 1-minute intervals, turning and rearranging between intervals. Let stand covered for 3 minutes.',
 Oven:'Bake in a shallow oven-safe dish at 400°F. Begin checking after 10 minutes.',
 'Air fryer':'Air fry in one layer at 375°F, turning halfway. Begin checking after 8 minutes.'
 })[heat]+' Check several pieces with a food thermometer. Continue cooking until all centers reach '+target+'. Transfer to a clean plate.'
},15)
part('veg',a=>{
 use(heat)
 return 'Wash and chop the '+a+'. '+(!heat?'Serve raw.':{
 Stovetop:'Cook in a covered nonstick skillet over medium-low heat until tender, stirring often.',
 Microwave:'Cook in a vented microwave-safe dish in 1-minute intervals, stirring until tender.',
 Oven:'Roast in a covered baking dish at 375°F until tender, checking after 10 minutes.',
 'Air fryer':'Cook in a secured, covered air-fryer-safe dish at 350°F until tender, checking after 6 minutes.'
 }[heat])
},heat?10:0)
part('egg',()=>{
 use(heat)
 return heat==='Microwave'?eggMicrowave:heat==='Stovetop'?'Scramble beaten eggs in a nonstick skillet until set through to 160°F.':'Beat eggs in a heat-safe ramekin. '+(heat==='Oven'?'Bake':'Air fry')+' at 325°F until set and 160°F throughout, checking after 8 minutes.'
},10)
part('fresh fruit',a=>'Cut the '+a+' into bite-size pieces.')
part('flavor',a=>'Finely chop or juice the '+a+' as appropriate. Fold in a little at a time to taste.')
part('dairy',a=>'Grate or crumble the '+a+' over the prepared ingredients.')
const base=keys.find(has('toast'))
const toastable=base==='bread'&&toast
if(base&&toastable){use(toast);steps.push(toastMethod[toast]);time+=5}
if(base&&!toastable)steps.push('Use ready-to-eat '+base+' as the base.')
steps.push(({Toast:'Spoon the prepared toppings onto the base.',Skillet:'Combine the prepared ingredients in the pan. Toss gently off the heat and serve immediately.',Salad:'Toss the prepared ingredients gently in a wide bowl and serve.',Bowl:'Arrange the ingredients in layers, with the heartiest items underneath. Serve immediately.','Fruit Bowl':'Layer everything in a small bowl, finishing with any crunchy toppings.'})[style])
let name=keys.filter(k=>type.get(k)!=='toast').slice(0,2).map(title).join(' & ')+' '+(style==='Toast'&&!keys.includes('bread')?title(keys.find(has('toast'))):style)
if(!toastable)name=name.replace(/Toast$/, 'Open Sandwich')
if(!used.size&&style==='Skillet')name=name.replace(/Skillet$/,'Bowl')
return {device:[...used].join(' + ')||cold,name:name.trim(),time,keys,list:keys.map(k=>quantities[type.get(k)]+' '+k),steps,generated:true,id:'gen:'+originalStyle+':'+keys.join('|')}
}
function suggestions(){
let out=[],usable=pantry.filter(usableFood)
for(let sweet of [false,true]){
let pool=usable.filter(has(sweet?'fruit creamy crunch toast':'grain tuber meat fish plant egg veg fresh dairy toast flavor'))
if(!pool.some(has(sweet?'fruit creamy':'grain tuber meat fish plant egg veg fresh toast')))continue
pool.sort((a,b)=>Number(has('flavor')(a))-Number(has('flavor')(b)))
let seen=new Set(),keys=pool.filter(k=>{let g=type.get(k);if(['meat','fish','grain','toast'].includes(g)&&seen.has(g))return false;seen.add(g);return true}).slice(0,8)
let candidates=styles.filter(s=>keys.some(has('toast'))?s.name==='Toast':sweet?s.name==='Fruit Bowl':s.name==='Bowl'||s.name==='Skillet'||(s.name==='Salad'&&keys.some(has('fresh'))))
candidates.sort((a,b)=>b.score(keys)-a.score(keys))
if(keys.length>1||!canUse('Stovetop')||!recipes.some(r=>r.keys.length===1&&r.keys[0]===keys[0]))out.push(compose(keys,candidates[variation%candidates.length].name))
}
return out
}
if(!globalThis.LanguageModel)$('generate').textContent='Try another cooking style'
const custom=JSON.parse(localStorage.palCustom||'[]')
let visible=[],aiRecipe=null,variation=0
const safe=r=>r.keys.every(k=>pantry.includes(k)&&allowed(k))
function generated(){
let a=[...extraRecipes(),...suggestions()]
if(['milk','flour','eggs'].every(k=>pantry.includes(k)&&allowed(k)))a.unshift({id:'cakes',generated:true,name:'Thin Breakfast Pancakes',time:15,keys:['milk','flour','eggs'],list:['½ cup milk','½ cup flour','1 egg'],steps:['Whisk milk and egg together, then stir in flour until smooth.','Spread a thin layer in a warm nonstick skillet. Flip once the edges lift and cook until set through to 160°F. Repeat with remaining batter.']})
if(aiRecipe&&safe(aiRecipe))a.unshift(aiRecipe)
return a
}
function saveCard(i){
let r=visible[i]
if(r.generated&&!custom.some(x=>x.id===r.id)){custom.push(r);localStorage.palCustom=JSON.stringify(custom)}
toggle(favs,r.id)
}
function filteredOut(){return pantry.filter(k=>type.has(k)&&!allowed(k))}

// Approximate kcal, protein, carbohydrate and fat (g) per default recipe measure.
// Group order follows the ingredient dictionary. Explicit overrides below handle other portions.
const measures={
 grain:'205 4.3 44.5 .4|220 8 43 1.3|222 8 39 3.6|220 7 40 3|176 6 36 .3|210 7 42 1|193 3.5 44 .7|220 8 43 1|190 5 26 7',
 tuber:'116 3 26 .2|114 2 27 .1|63 1 16 .1|58 2 13 .2',
 veg:'16 1.3 3 .2|26 .6 6 .1|20 .7 5 .2|10 .7 2 .2|4 .4 .6 .1|8 1 1 .1|13 1.5 2.5 .1|9 .6 1 .3|72 2.5 16 1|67 4 12 .3|16 1 4 .1|11 .6 3 0|13 1 3 .1|10 .4 2 .1|19 1.5 4 .1|7 .4 1.5 .1|40 2 8 .3',
 fresh:'16 .8 3.5 .2|120 1.5 6.4 11|8 .3 2 0|4 .3 1 0|3 .3 .4 .1|9 .4 2 .1|77 .6 4 7|9 .4 2 .1',
 flavor:'13 .6 3 0|4 .1 1 0|2 .1 .4 0|1 0 .1 0|4 .1 1 0|4 .1 1 0|5 .1 1 0|1 0 0 0|1 .1 .2 0|4 .1 1 0',
 meat:'136 26 0 3|230 23 0 15|200 23 0 11|130 27 0 2|172 22 0 9|340 16 2 30|190 24 0 10|240 24 0 16|470 14 2 45|160 22 2 7|162 20 0 9',
 fish:'235 23 0 15|96 23 0 .6|115 23 0 2|93 20 0 .8|109 23 0 2|125 27 0 1|100 21 0 1|90 19 0 1|78 14 4 .6|96 23 0 .6|97 13 4 2.5|84 14 3 1',
 plant:'135 7.3 22.5 2|115 7.5 20 .5|114 7.6 20 .5|112 7.7 20 .4|115 9 20 .4|145 16 4 8|94 9 7 4|123 8 22 .6|125 9 23 .5',
 egg:'144 12.6 .8 9.6',
 dairy:'57 3.5 .5 4.7|57 3.5 .5 4.7|42 3.5 .5 3|43 3.8 .4 2.9|50 2.7 .7 4|100 2 2 10|52 3 0 4',
 toast:'80 3 15 1|140 4 24 4|270 10 53 1.5|165 5 33 1|150 4 25 4',
 fruit:'67 .8 17 .2|32 .2 8 .1|42 .5 11 .2|25 .5 6 .2|50 .7 12 .3|30 .7 7 .2|52 .5 14 .1|41 .5 11 .1|43 .9 11 .1|40 .3 11 .1|32 .7 7 .4|35 .5 8 .3|23 .5 6 .1',
 creamy:'75 4 6 4|75 12 4 1|100 13 5 3',
 crunch:'19 .7 3.4 .4|35 1 5 1.5|52 2 2 4.5|48 1 1 5|52 2 2 4.5|95 4 3.5 8|64 0 17 0|49 1.6 3 4|47 .6 1 5|45 1.6 2 3.6|54 1 1.5 5|62 1.3 1 6|57 1 1 6|64 .7 1 7|98 3.4 3 9|94 3 5 8|52 1.6 2 4.5'
}
const nutrients=new Map()
for(const [group,line] of Object.entries(measures)){
 const names=groups[group].split('|')
 line.split('|').forEach((v,i)=>nutrients.set(names[i],v.split(' ').map(Number)))
}
for(const [food,values] of Object.entries({milk:[61,4,6,2.4],'almond milk':[16,.5,.7,1.3],'soy milk':[40,3.5,2,2],water:[0,0,0,0],oil:[40,0,0,4.5],flour:[228,6.5,48,.6]}))nutrients.set(food,values)
const portions={'1 egg':[72,6.3,.4,4.8],'1 banana':[105,1.3,27,.4],'1 tomato':[22,1,5,.2],'½ onion':[22,.6,5,0],'½ lemon':[9,.3,3,0],'1 clove garlic':[4,.2,1,0],'2 cloves garlic':[9,.4,2,0],'2 green onions':[10,.6,2,0],'6 leaves basil':[1,.1,.1,0],'4 leaves basil':[1,0,.1,0],'2 oz egg-free pasta':[200,7,42,1],'4 oz chicken':[187,35,0,4],'⅓ cup dry rice':[225,4.5,50,.5],'½ cup oats':[152,5,27,3]}
function nutrition(r){
 const total=[0,0,0,0]
 for(const [i,k] of r.keys.entries()){
  const label=r.list[i]
  const amount=r.generated&&k==='chicken'?nutrients.get(k):portions[label]||nutrients.get(k)
  if(!amount)return null
  const multiplier=k==='tomatoes'&&label.startsWith('2 cups')?4:['tomatoes','spinach','chickpeas'].includes(k)&&label.startsWith('1 cup ')?2:1
  amount.forEach((value,j)=>total[j]+=value*multiplier)
 }
 return total.map(x=>Math.round(x))
}
function macros(r,full=false){
 const values=nutrition(r)
 if(!values)return '<small>Nutrition estimate unavailable</small>'
 const [kcal,p,c,f]=values
 if(!full)return '<small class="summary">'+kcal+' kcal · '+p+' g protein<br>'+c+' g carbs · '+f+' g fat</small>'
 return '<h4>Estimated nutrition per serving</h4><div class="macros">'+['Calories','Protein','Carbs','Fat'].map((label,i)=>'<div><b>'+values[i]+(i?' g':' kcal')+'</b>'+label+'</div>').join('')+'</div><small>Based on the listed amounts for one serving. Brands and preparation vary. Optional seasonings are excluded. Bread servings use one slice.</small>'
}
let meal='All meals'
const mealNames=['All meals','Breakfast','Lunch','Dinner','Snacks']
const mealTags=['LD','LD','LD','LD','BL','LD','LD','LD','B','BLD','BLS','LS','LD','BL','BLS','B','BS','LS']
function tags(r){
 if(Number.isInteger(r.id))return mealTags[r.id]
 if(r.id==='cakes')return 'B'
 if(r.id==='smoothie')return 'BS'
 if(r.id==='rice-pot')return 'LD'
 const any=g=>r.keys.some(has(g))
 if(any('fruit creamy'))return 'BS'
 if(any('fish meat'))return 'LD'
 if(any('egg'))return any('grain tuber')?'BLD':'BL'
 if(any('grain tuber'))return 'LD'
 if(any('toast'))return 'BLS'
 if(any('plant'))return 'LDS'
 return 'LS'
}
function mealTypes(r){return mealNames.slice(1).filter(label=>tags(r).includes(label[0]))}
function chooseMeal(m){meal=m;aiRecipe=null;variation=0;$('status').textContent='';render()}
function mealBar(){
 $('meals').replaceChildren(...mealNames.map(m=>{
 const b=document.createElement('button')
 b.textContent=m;b.classList.toggle('active',m===meal);b.setAttribute('aria-pressed',String(m===meal));b.onclick=()=>chooseMeal(m);return b
 }))
}
function mealIdeas(){
 const patterns={
 Breakfast:[['egg veg dairy flavor','Skillet'],['fruit creamy crunch','Fruit Bowl'],['toast egg fresh','Toast']],
 Lunch:[['toast meat plant fresh dairy','Toast'],['fresh veg plant fish flavor','Salad'],['grain meat plant veg flavor','Bowl']],
 Dinner:[['meat fish tuber veg flavor','Skillet'],['grain plant meat fish veg dairy','Bowl']],
 Snacks:[['fruit crunch creamy','Fruit Bowl'],['toast fresh dairy','Toast'],['fresh veg plant','Salad']]
 }
 const results=[]
 for(const [order,style] of patterns[meal]||[]){
 const keys=[]
 for(const group of order.split(' ')){
 if(group==='fish'&&keys.some(has('meat')))continue
 const food=pantry.find(k=>type.get(k)===group&&usableFood(k))
 if(food)keys.push(food)
 }
 if(keys.length<2||style==='Toast'&&!keys.some(has('toast'))||!keys.some(has('egg grain tuber meat fish fresh toast fruit plant veg creamy')))continue
 results.push(compose(keys,style))
 }
 return results
}

function render(){
mealBar()
showKitchen()
localStorage.pantryPal=JSON.stringify([pantry,diet,favs])
chips('items',pantry,pantry,' ×');chips('tips',vocab.filter(x=>!pantry.includes(x)&&x!=='salt').slice(0,12),pantry,' +');chips('diets',options,diet)
$('heading').textContent=savedOnly?'Saved recipes':'Recipes for you'
$('saved').classList.toggle('active',savedOnly);$('find').classList.toggle('active',!savedOnly)
let a=savedOnly?[...extraRecipes(),...custom,...recipes].filter(r=>favs.includes(r.id)):[...mealIdeas(),...generated(),...recipes,...custom.filter(r=>favs.includes(r.id))]
visible=a.filter((r,i)=>safe(r)&&a.findIndex(x=>x.id===r.id)===i).map(adapt).filter(Boolean).filter(r=>meal==="All meals"||mealTypes(r).includes(meal))
visible.sort((a,b)=>[Number(!!b.ai)-Number(!!a.ai)||b.keys.length-a.keys.length,a.time-b.time,a.keys.length-b.keys.length,(nutrition(b)?.[1]||0)-(nutrition(a)?.[1]||0),(nutrition(a)?.[0]??Infinity)-(nutrition(b)?.[0]??Infinity)][$('sort').selectedIndex])
$('cards').innerHTML=visible.map((r,i)=>`<article><button class=save aria-label="Save ${r.name}" aria-pressed="${favs.includes(r.id)}" onclick="saveCard(${i})">${favs.includes(r.id)?'Saved':'Save'}</button><button style="display:block;padding:0;text-align:left;width:100%;border:none" onclick="openRecipe(${i})"><div class=info><span class=tag>${r.ai?'On-device AI':r.generated?'Pantry creation':'Ready to cook'}</span><h3>${r.name}</h3><div class=line>${r.time} min · ${r.keys.length} ingredients</div><small class=category>${mealTypes(r).join(" · ")}</small><small><b>${r.device}</b></small><small>${r.keys.join(' · ')}</small>${macros(r)}</div></button></article>`).join('')||'<div class=empty><h3>'+(savedOnly?'No saved matches':pantry.length&&meal!=='All meals'?'No matches for '+meal.toLowerCase():pantry.length?'Try another main ingredient':'What’s in your kitchen?')+'</h3><p>'+(savedOnly?'Saved dishes appear when their ingredients, appliances and filters match.':pantry.length?'Try All meals or add another ingredient. Your dietary and appliance filters stay on.':'Type a list like chicken, rice, broccoli or tap the quick buttons. Seasonings are optional.')+'</p></div>'
let unknown=pantry.filter(k=>!type.has(k));$('unknown').textContent=[unknown.length?'Skipped unrecognized items: '+unknown.join(', '):'',filteredOut().length?'Filtered out: '+filteredOut().join(', '):''].filter(Boolean).join(' · ')
$('generate').disabled=!pantry.some(allowed)
}
function openRecipe(i){
let r=visible[i];$('detail').innerHTML=`<div class=row><h2>${r.name}</h2><button onclick="$('detail').close()" aria-label=Close>×</button></div><p>1 serving · ${r.time} minutes · ${r.device}</p><p>${mealTypes(r).join(" · ")}</p>${macros(r,true)}<h4>Ingredients</h4><ul>${r.list.map(x=>'<li>'+x+'</li>').join('')}</ul><small>Seasonings are optional. Check quantities and labels, especially for egg-free pasta and vegan bread. Use cooked grains, pasta and legumes unless otherwise specified. Choose products that match your filters.</small><h4>Method</h4><ol>${r.steps.map(x=>'<li>'+x+'</li>').join('')}</ol>`;$('detail').showModal()
}
$('generate').onclick=async()=>{
let btn=$('generate'),status=$('status'),session
try{
btn.disabled=true;status.textContent='Creating a recipe on this device…'
let foods=pantry.filter(k=>usableFood(k)&&!has('extra')(k))
let model=globalThis.LanguageModel
if(!foods.length||!model||await model.availability()==='unavailable')throw Error()
session=await model.create({monitor:m=>m.addEventListener('downloadprogress',e=>status.textContent='Downloading browser model · '+Math.round(e.loaded*100)+'%')})
let schema={type:'object',properties:{ingredients:{type:'array',items:{type:'string',enum:foods}},style:{type:'string',enum:styles.map(s=>s.name)}},required:['ingredients','style'],additionalProperties:false}
let plan=JSON.parse(await session.prompt('Create one appealing dish for '+meal+' using only a compatible subset of '+foods.join(', ')+'. Choose a cooking style. Toast requires bread or flatbread. Return JSON with ingredients and style.',{responseConstraint:schema}))
let keys=[...new Set(plan.ingredients)]
if(!keys.length||!keys.every(k=>foods.includes(k)&&pantry.includes(k)&&usableFood(k))||!styles.some(s=>s.name===plan.style)||((plan.style==='Toast')!==keys.some(has('toast'))))throw Error()
aiRecipe={...compose(keys,plan.style),ai:true};savedOnly=false;status.textContent='Your browser AI selected the ingredients and cooking style.'
}catch{variation++;savedOnly=false;aiRecipe=null;status.textContent='Using the local cooking-style model. Some combinations only support one style.'}
finally{session?.destroy();render()}
}
render()
