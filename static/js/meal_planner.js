// Minimal JS to call the meal-plan generator and allow CSV export
function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
}

async function generatePlan() {
  const days = parseInt(document.getElementById('days').value || 3, 10);
  const meals_per_day = parseInt(document.getElementById('meals_per_day').value || 3, 10);
  const daily_calories_target = parseInt(document.getElementById('calories').value || 2000, 10);
  const preferences = document.getElementById('preferences').value || '';

  const payload = { days, meals_per_day, daily_calories_target, preferences };

  const csrftoken = getCookie('csrftoken');

  const res = await fetch('/api/v1/meal-plans/generate/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': csrftoken || ''
    },
    body: JSON.stringify(payload)
  });

  if (!res.ok) {
    document.getElementById('result').innerText = 'Failed to generate plan.';
    return;
  }

  const data = await res.json();
  renderPlan(data);
  // enable CSV export (non-persisted plan export endpoint expects POST with same payload)
  const exportBtn = document.getElementById('export_csv');
  exportBtn.disabled = false;
  exportBtn.onclick = () => exportCSV(payload);
}

function renderPlan(data) {
  const container = document.getElementById('result');
  container.innerHTML = '';
  if (!data || !data.plan) {
    container.innerText = 'No plan returned.';
    return;
  }

  const plan = data.plan;
  plan.forEach(day => {
    const dayEl = document.createElement('div');
    dayEl.className = 'day';
    const title = document.createElement('h3');
    title.innerText = `Day ${day.date || day.day}`;
    dayEl.appendChild(title);

    day.meals.forEach(meal => {
      const mealEl = document.createElement('div');
      mealEl.className = 'meal';
      mealEl.innerHTML = `<strong>${meal.meal_type || 'Meal'}</strong>: ${meal.recipe ? meal.recipe.name : meal.name || meal.recipe_name || 'Recipe'}`;
      dayEl.appendChild(mealEl);
    });

    container.appendChild(dayEl);
  });

  if (data.shopping_list && Object.keys(data.shopping_list).length) {
    const shopTitle = document.createElement('h3');
    shopTitle.innerText = 'Shopping List';
    container.appendChild(shopTitle);
    const ul = document.createElement('ul');
    for (const [name, qty] of Object.entries(data.shopping_list)) {
      const li = document.createElement('li');
      li.innerText = `${name}: ${qty}`;
      ul.appendChild(li);
    }
    container.appendChild(ul);
  }
}

async function exportCSV(payload) {
  const csrftoken = getCookie('csrftoken');
  const res = await fetch('/api/v1/meal-plans/export-shopping-csv/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': csrftoken || ''
    },
    body: JSON.stringify(payload)
  });

  if (!res.ok) {
    alert('Failed to generate CSV');
    return;
  }

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'shopping_list.csv';
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

document.getElementById('generate').addEventListener('click', generatePlan);
