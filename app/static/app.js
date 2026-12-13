const form = document.getElementById('recipe-form');
const ingredientField = document.getElementById('ingredients');
const recipeList = document.getElementById('recipe-list');
const emptyState = document.getElementById('empty-state');
const loadingState = document.getElementById('loading-state');
const errorState = document.getElementById('error-state');
const countLabel = document.getElementById('results-count');
const titleLabel = document.getElementById('results-title');
const submitButton = document.getElementById('submit-button');

function checkedValues(containerId) {
  return [...document.querySelectorAll(`#${containerId} input:checked`)].map(input => input.value);
}
function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}
function showState(state) {
  emptyState.classList.toggle('hidden', state !== 'empty');
  loadingState.classList.toggle('hidden', state !== 'loading');
  errorState.classList.toggle('hidden', state !== 'error');
  recipeList.classList.toggle('hidden', state !== 'results');
}
function formatTag(value) {
  return value.replaceAll('_', '-').replace(/\b\w/g, ch => ch.toUpperCase());
}
function renderRecipes(results, message) {
  recipeList.innerHTML = '';
  countLabel.textContent = `${results.length} ${results.length === 1 ? 'recipe' : 'recipes'}`;
  titleLabel.textContent = results.length ? 'Made for your pantry' : 'No close matches yet';
  if (!results.length) {
    showState('empty');
    emptyState.querySelector('h4').innerHTML = 'Try a different<br />combination.';
    emptyState.querySelector('p').textContent = message;
    return;
  }
  showState('results');
  for (const recipe of results) {
    const card = document.createElement('article');
    card.className = 'recipe-card';
    const matched = recipe.matched_ingredients || [];
    const missing = recipe.missing_ingredients || [];
    const tags = (recipe.diets || []).slice(0, 5).map(tag => `<span class="recipe-tag">${escapeHtml(formatTag(tag))}</span>`).join('');
    const steps = (recipe.steps || []).map(step => `<li>${escapeHtml(step)}</li>`).join('');
    card.innerHTML = `
      <div class="recipe-card-top"><div><div class="recipe-category">${escapeHtml(recipe.cuisine || 'Recipe idea')}</div><h4>${escapeHtml(recipe.title)}</h4></div><span class="match-pill">${escapeHtml(recipe.match_percent)}% match</span></div>
      <p class="recipe-desc">${escapeHtml(recipe.description)}</p>
      <div class="recipe-meta"><span>◷ ${escapeHtml(recipe.prep_minutes)} min</span><span>♙ ${escapeHtml(recipe.requested_servings || recipe.servings)} servings</span></div>
      <div class="tag-row">${tags}</div>
      <div class="match-line"><strong>You have ${matched.length} of ${recipe.ingredients.length} core ingredients:</strong> ${matched.map(escapeHtml).join(', ')}</div>
      <div class="missing-line"><b>Still needed:</b> ${missing.length ? missing.map(escapeHtml).join(', ') : 'Nothing from the core ingredient list.'}</div>
      <details><summary>See ingredients and cooking steps</summary><ol>${steps}</ol><p class="missing-line"><b>Listed allergens:</b> ${recipe.allergens.length ? recipe.allergens.map(escapeHtml).join(', ') : 'None listed in this recipe record.'}</p></details>`;
    recipeList.appendChild(card);
  }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  errorState.textContent = '';
  const ingredients = ingredientField.value.trim();
  if (!ingredients) {
    errorState.textContent = 'Add at least one ingredient first.';
    showState('error');
    return;
  }
  const payload = {
    ingredients,
    dietary_preferences: checkedValues('diet-options'),
    avoid_ingredients: document.getElementById('avoid-ingredients').value,
    allergens_to_avoid: checkedValues('allergen-options'),
    servings: Number(document.getElementById('servings').value),
    limit: 5
  };
  submitButton.disabled = true;
  showState('loading');
  try {
    const response = await fetch('/api/recipes/recommend', {
      method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)
    });
    if (!response.ok) throw new Error(`Recipe service returned ${response.status}`);
    const data = await response.json();
    renderRecipes(data.results || [], data.message || 'Try adjusting your ingredients or filters.');
  } catch (error) {
    errorState.textContent = `We couldn't load recipe matches. ${error.message}`;
    showState('error');
  } finally {
    submitButton.disabled = false;
  }
});

document.getElementById('demo-pantry').addEventListener('click', () => {
  ingredientField.value = 'chickpeas, spinach, tomato, onion, garlic, rice, lemon';
  document.querySelector('#diet-options input[value="vegan"]').checked = true;
  document.querySelector('#diet-options input[value="dairy_free"]').checked = true;
});
