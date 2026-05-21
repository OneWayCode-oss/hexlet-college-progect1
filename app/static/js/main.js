// Основной JavaScript файл приложения

const ingredientsState = new Set();

function normalizeIngredient(value) {
    return value.trim().toLowerCase().replace(/,+$/, '');
}

function addIngredient(value) {
    const ingredient = normalizeIngredient(value);
    if (!ingredient) return;
    if (ingredientsState.has(ingredient)) return;
    ingredientsState.add(ingredient);
    renderIngredientChips();
    updateHiddenIngredients();
}

function removeIngredient(value) {
    const ingredient = normalizeIngredient(value);
    if (!ingredient) return;
    ingredientsState.delete(ingredient);
    renderIngredientChips();
    updateHiddenIngredients();
}

function renderIngredientChips() {
    const chipList = document.getElementById('ingredient-chips');
    if (!chipList) return;
    chipList.innerHTML = '';
    ingredientsState.forEach(ingredient => {
        const chip = document.createElement('div');
        chip.className = 'ingredient-chip';
        chip.innerHTML = `${ingredient}<button type="button" aria-label="Удалить ${ingredient}" data-remove="${ingredient}">×</button>`;
        chipList.appendChild(chip);
    });
}

function updateHiddenIngredients() {
    const hiddenField = document.getElementById('ingredients-hidden');
    if (!hiddenField) return;
    hiddenField.value = Array.from(ingredientsState).join(', ');
}

function syncInputToChips() {
    const input = document.getElementById('ingredient-entry');
    if (!input) return;
    const value = input.value.trim();
    if (!value) return;
    value.split(',').forEach(part => addIngredient(part));
    input.value = '';
}

function populateIngredientsFromHiddenField() {
    const hiddenField = document.getElementById('ingredients-hidden');
    if (!hiddenField || !hiddenField.value) return;
    hiddenField.value.split(',').forEach(part => {
        const ingredient = normalizeIngredient(part);
        if (ingredient) {
            ingredientsState.add(ingredient);
        }
    });
    renderIngredientChips();
}

function initializeIngredientControls() {
    const input = document.getElementById('ingredient-entry');
    const form = document.querySelector('.ingredient-form');

    populateIngredientsFromHiddenField();

    if (input) {
        input.addEventListener('keydown', event => {
            if (event.key === 'Enter') {
                event.preventDefault();
                syncInputToChips();
            }
        });
    }

    document.getElementById('quick-ingredient-chips')?.addEventListener('click', event => {
        const button = event.target.closest('.quick-chip');
        if (button) {
            addIngredient(button.textContent);
        }
    });

    document.addEventListener('click', event => {
        const removeButton = event.target.closest('[data-remove]');
        if (removeButton) {
            removeIngredient(removeButton.dataset.remove);
        }
    });

    if (form) {
        form.addEventListener('submit', event => {
            syncInputToChips();
            if (!ingredientsState.size) {
                event.preventDefault();
                showAlert('Добавь хотя бы один ингредиент, чтобы найти рецепт.', 'warning');
            }
        });
    }
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    const container = document.querySelector('main .container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alertDiv);
            bsAlert.close();
        }, 5000);
    }
}

function formatTime(minutes) {
    if (minutes < 60) {
        return `${minutes} мин`;
    }
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return mins > 0 ? `${hours}ч ${mins}мин` : `${hours}ч`;
}

document.addEventListener('DOMContentLoaded', function() {
    initializeIngredientControls();

    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.forEach(function (tooltipTriggerEl) {
        new bootstrap.Tooltip(tooltipTriggerEl);
    });

    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.forEach(function (popoverTriggerEl) {
        new bootstrap.Popover(popoverTriggerEl);
    });
});

window.RecipeApp = {
    showAlert,
    formatTime,
    addIngredient,
    removeIngredient,
    updateHiddenIngredients,
};
