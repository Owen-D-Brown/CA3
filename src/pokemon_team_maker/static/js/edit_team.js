async function loadPokemon(select) {
    const card = select.closest(".team-card");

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
        input.value = 0;
    }

    updateBudget(card);
}

function updateBudget(card) {
    let spent = 0;

    for (const input of card.querySelectorAll(".stat")) {
        const investment = Number(input.value) || 0;
        const base = Number(input.dataset.base) || 0;

        spent += investment;
        input.closest(".stat-row").querySelector(".total").textContent =
            base + investment;
    }

    card.querySelector(".budget").textContent =
        `Stat budget: ${spent} / ${card.dataset.budget}`;
}

function setupPokemonListeners() {
    const pokemonSelects = document.querySelectorAll(".pokemon");

    for (const select of pokemonSelects) {
        select.addEventListener("change", () => {
            loadPokemon(select);
        });
    }
}
function readStats(card) {
    const stats = {};

    for (const input of card.querySelectorAll(".stat")) {
        stats[input.name] = Number(input.value) || 0;
    }

    return stats;
}

function packTeam() {
    const slots = [];

    for (const card of document.querySelectorAll(".team-card")) {
        const pokemonSelect = card.querySelector(".pokemon");

        if (!pokemonSelect.value) {
            continue;
        }

        const abilitySelect = card.querySelector(".ability");
        const natureSelect = card.querySelector(".nature");
        const moveSelects = [...card.querySelectorAll(".move")];

        const moves = [];

        for (const select of moveSelects) {
            if (select.value) {
                moves.push(Number(select.value));
            }
        }

        const slotNumber = card.dataset.slot;

        if (!abilitySelect.value) {
            throw new Error(`Slot ${slotNumber}: choose an ability.`);
        }

        if (!natureSelect.value) {
            throw new Error(`Slot ${slotNumber}: choose a nature.`);
        }

        if (moves.length === 0) {
            throw new Error(`Slot ${slotNumber}: choose at least one move.`);
        }

        slots.push({
            slot_number: Number(slotNumber),
            pokemon_id: Number(pokemonSelect.value),
            nickname: card.querySelector(".nickname").value || null,
            ability_id: Number(abilitySelect.value),
            nature_id: Number(natureSelect.value),
            moves,
            stats: readStats(card),
        });
    }

    return { slots };
}

async function saveTeam(event) {
    event.preventDefault();

    const errorBox = document.querySelector(".save-error");

    let payload;

    try {
        payload = packTeam();
    } catch (error) {
        errorBox.textContent = error.message;
        errorBox.hidden = false;
        return;
    }

    const button = event.currentTarget.querySelector('button[type="submit"]');
    button.disabled = true;

    try {
        const response = await fetch("/team/edit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content
            },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            window.location.assign("/profile");
            return;
        }

        const body = await response.json();

        errorBox.textContent = body.error || "Could not save team.";
        errorBox.hidden = false;

    } finally {
        button.disabled = false;
    }
}

document.getElementById("team-form").addEventListener("submit", saveTeam);
for (const input of document.querySelectorAll(".stat")) {
    input.addEventListener("input", () => {
        updateBudget(input.closest(".team-card"));
    });
}
document.getElementById("cancel-button").addEventListener("click", () => {
    window.location.assign("/profile");
});
setupPokemonListeners()
