async function loadPokemon(select) {
    const card = select.closest(".team-card");

    // Hide Pokémon-specific controls if no Pokémon is selected.
    card.querySelector(".slot-card").hidden = !select.value;

    if (!select.value) {
        return;
    }

    const response = await fetch(`/team/edit/pokemon/${select.value}`);
    const pokemon = await response.json();

    updatePokemonCard(card, pokemon);
}
function updatePokemonCard(card, pokemon) {
    // Update sprite
    const image = card.querySelector(".sprite");

    if (pokemon.sprite_path) {
        image.src = `/static/${pokemon.sprite_path}`;
        image.hidden = false;
    } else {
        image.hidden = true;
    }

    // Update abilities
    const abilitySelect = card.querySelector(".ability");
    abilitySelect.replaceChildren();

    for (const ability of pokemon.abilities) {
        const option = new Option(ability.name, ability.id);
        abilitySelect.add(option);
    }

    // Update moves
    const moveSelects = card.querySelectorAll(".move");

    for (const moveSelect of moveSelects) {
        moveSelect.replaceChildren(new Option("None", ""));

        for (const move of pokemon.moves) {
            const option = new Option(move.name, move.id);
            moveSelect.add(option);
        }
    }

    // Update stats
    const statInputs = card.querySelectorAll(".stat");

    for (const input of statInputs) {
        const base = pokemon.stats[input.name];

        input.dataset.base = base;
        input.value = base;
    }

    updateBudget(card);
}

function setupPokemonListeners() {
    const pokemonSelects = document.querySelectorAll(".pokemon");

    for (const select of pokemonSelects) {
        select.addEventListener("change", () => {
            loadPokemon(select);
        });
    }
}

setupPokemonListeners()