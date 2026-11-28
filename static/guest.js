
(() => {
    "use strict";

    const PROFILE_KEY = "rabbitHoleGuestProfile";
    const DATA_KEY = "rabbitHoleGuestData";
    const COUNTER_KEY = "rabbitHoleGuestCounter";

    const isGuest = document.body.dataset.guestMode !== "false";

    if (!isGuest) return;

    function read(key, fallback) {
        try {
            const value = localStorage.getItem(key);
            return value ? JSON.parse(value) : fallback;
        } catch (error) {
            console.error("Guest storage could not be read:", error);
            return fallback;
        }
    }

    function write(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
            return true;
        } catch (error) {
            console.error("Guest storage could not be saved:", error);
            alert("Your browser could not save this information. Check your browser storage settings.");
            return false;
        }
    }

    function getProfile() {
        let profile = read(PROFILE_KEY, null);

        if (!profile) {
            let counter = Number(localStorage.getItem(COUNTER_KEY) || 0);
            counter += 1;

            localStorage.setItem(COUNTER_KEY, String(counter));

            profile = {
                id: `Guest ${String(counter).padStart(3, "0")}`,
                displayName: `Guest ${String(counter).padStart(3, "0")}`,
                createdAt: new Date().toISOString()
            };

            write(PROFILE_KEY, profile);
        }

        // Support guest profiles created by the older version.
        if (!profile.displayName) {
            profile.displayName = profile.id;
            write(PROFILE_KEY, profile);
        }

        return profile;
    }

    function getData() {
        return read(DATA_KEY, {
            savedArticles: [],
            journeys: [],
            annotations: [],
            history: []
        });
    }

    function saveData(data) {
        return write(DATA_KEY, data);
    }

    const profile = getProfile();

    function updateProfile(displayName) {
        if (typeof displayName !== "string") return false;

        const cleanName = displayName.trim();

        if (!cleanName || cleanName.length > 80) {
            return false;
        }

        profile.displayName = cleanName;

        const saved = write(PROFILE_KEY, profile);

        if (saved) {
            document.querySelectorAll("[data-guest-name]").forEach(element => {
                element.textContent = cleanName;
            });

            const heading = document.getElementById("profile-heading-name");
            const display = document.getElementById("profile-display-name");
            const initial = document.getElementById("profile-initial");

            if (heading) heading.textContent = cleanName;
            if (display) display.textContent = cleanName;
            if (initial) initial.textContent = cleanName.charAt(0).toUpperCase();

            document.querySelectorAll("[data-guest-initial]").forEach(element => {
                element.textContent = cleanName.charAt(0).toUpperCase();
            });
        }

        return saved;
    }

    function recordHistory(item) {
        const data = getData();

        data.history = data.history.filter(
            entry => !(entry.id === item.id && entry.type === item.type)
        );

        data.history.unshift({
            ...item,
            visitedAt: new Date().toISOString()
        });

        data.history = data.history.slice(0, 100);
        saveData(data);
    }

    function toggleSavedArticle(item) {
        const data = getData();

        const index = data.savedArticles.findIndex(
            article => String(article.id) === String(item.id)
        );

        if (index >= 0) {
            data.savedArticles.splice(index, 1);
        } else {
            data.savedArticles.unshift({
                ...item,
                savedAt: new Date().toISOString()
            });
        }

        saveData(data);
        return index < 0;
    }

    function createJourney(title, item) {
        const data = getData();

        let journey = data.journeys.find(
            entry => entry.title.toLowerCase() === title.toLowerCase()
        );

        if (!journey) {
            journey = {
                id: `journey-${Date.now()}`,
                title,
                createdAt: new Date().toISOString(),
                articles: []
            };

            data.journeys.unshift(journey);
        }

        if (item) {
            const alreadyAdded = journey.articles.some(
                article => String(article.id) === String(item.id)
            );

            if (!alreadyAdded) {
                journey.articles.push(item);
            }
        }

        saveData(data);
        return journey;
    }

    function saveAnnotation(articleId, annotation) {
        const data = getData();

        data.annotations.unshift({
            id: `annotation-${Date.now()}-${Math.random().toString(16).slice(2)}`,
            articleId: String(articleId),
            ...annotation,
            createdAt: new Date().toISOString()
        });

        saveData(data);
        return true;
    }

    function getAnnotations(articleId) {
        return getData().annotations.filter(
            item => item.articleId === String(articleId)
        );
    }

    function deleteAnnotation(id) {
        const data = getData();

        data.annotations = data.annotations.filter(
            item => item.id !== id
        );

        saveData(data);
    }

    function createElement(tag, text, className) {
        const element = document.createElement(tag);
        element.textContent = text || "";

        if (className) element.className = className;

        return element;
    }

    function renderDashboard() {
        const profileName = document.getElementById("guest-name");
        if (profileName) profileName.textContent = profile.displayName;

        const stats = {
            saved: document.getElementById("guest-saved-count"),
            journeys: document.getElementById("guest-journey-count"),
            annotations: document.getElementById("guest-annotation-count"),
            history: document.getElementById("guest-history-count")
        };

        const data = getData();

        if (stats.saved) stats.saved.textContent = data.savedArticles.length;
        if (stats.journeys) stats.journeys.textContent = data.journeys.length;
        if (stats.annotations) stats.annotations.textContent = data.annotations.length;
        if (stats.history) stats.history.textContent = data.history.length;

        const savedContainer = document.getElementById("guest-saved-list");
        const journeyContainer = document.getElementById("guest-journey-list");
        const annotationContainer = document.getElementById("guest-annotation-list");
        const historyContainer = document.getElementById("guest-history-list");

        if (savedContainer) {
            savedContainer.replaceChildren();

            data.savedArticles.forEach(article => {
                const item = createElement("div", "", "guest-list-item");
                const link = createElement("a", article.title);
                link.href = article.url;

                const remove = createElement("button", "Remove");
                remove.type = "button";
                remove.addEventListener("click", () => {
                    toggleSavedArticle(article);
                    renderDashboard();
                });

                item.append(link, remove);
                savedContainer.appendChild(item);
            });

            if (!data.savedArticles.length) {
                savedContainer.textContent = "You haven't saved any articles yet.";
            }
        }

        if (journeyContainer) {
            journeyContainer.replaceChildren();

            data.journeys.forEach(journey => {
                const item = createElement("div", "", "guest-list-item");
                const details = createElement(
                    "div",
                    `${journey.title} · ${journey.articles.length} item(s)`
                );

                const remove = createElement("button", "Delete");
                remove.type = "button";
                remove.addEventListener("click", () => {
                    const updated = getData();
                    updated.journeys = updated.journeys.filter(
                        entry => entry.id !== journey.id
                    );
                    saveData(updated);
                    renderDashboard();
                });

                item.append(details, remove);
                journeyContainer.appendChild(item);

                journey.articles.forEach(article => {
                    const link = createElement("a", `↳ ${article.title}`);
                    link.href = article.url;
                    link.className = "guest-journey-article";
                    journeyContainer.appendChild(link);
                });
            });

            if (!data.journeys.length) {
                journeyContainer.textContent = "You haven't created any journeys yet.";
            }
        }

        if (annotationContainer) {
            annotationContainer.replaceChildren();

            data.annotations.forEach(annotation => {
                const item = createElement("div", "", "guest-list-item");
                const details = createElement(
                    "div",
                    `${annotation.type}: ${annotation.selectedText || annotation.note}`
                );

                const remove = createElement("button", "Delete");
                remove.type = "button";
                remove.addEventListener("click", () => {
                    deleteAnnotation(annotation.id);
                    renderDashboard();
                });

                item.append(details, remove);
                annotationContainer.appendChild(item);
            });

            if (!data.annotations.length) {
                annotationContainer.textContent = "You haven't made any annotations yet.";
            }
        }

        if (historyContainer) {
            historyContainer.replaceChildren();

            data.history.forEach(entry => {
                const link = createElement("a", entry.title);
                link.href = entry.url;
                link.className = "guest-history-item";
                historyContainer.appendChild(link);
            });

            if (!data.history.length) {
                historyContainer.textContent = "Your reading history is empty.";
            }
        }
    }

    // Update guest profile labels wherever they appear.
    document.querySelectorAll("[data-guest-name]").forEach(element => {
        element.textContent = profile.displayName;
    });

    // Keep guest avatar initials in sync with the saved display name.
    document.querySelectorAll("[data-guest-initial]").forEach(element => {
        element.textContent = (profile.displayName || profile.id).charAt(0).toUpperCase();
    });

    // Guest account dropdown: works on pages that include the account menu.
    document.querySelectorAll("[data-account-menu]").forEach(menu => {
        const toggle = menu.querySelector("[data-account-menu-toggle]");
        const panel = menu.querySelector("[data-account-menu-panel]");

        if (!toggle || !panel) return;

        const closeMenu = () => {
            panel.hidden = true;
            toggle.setAttribute("aria-expanded", "false");
        };

        toggle.addEventListener("click", event => {
            event.stopPropagation();
            const willOpen = panel.hidden;
            panel.hidden = !willOpen;
            toggle.setAttribute("aria-expanded", String(willOpen));
        });

        panel.addEventListener("click", event => {
            event.stopPropagation();
        });

        document.addEventListener("click", event => {
            if (!menu.contains(event.target)) closeMenu();
        });

        document.addEventListener("keydown", event => {
            if (event.key === "Escape") {
                closeMenu();
                toggle.focus();
            }
        });
    });

    // Record the current topic or article in local reading history.
    const historyElement = document.querySelector("[data-guest-history]");

    if (historyElement) {
        recordHistory({
            id: historyElement.dataset.guestId,
            type: historyElement.dataset.guestType,
            title: historyElement.dataset.guestTitle,
            url: historyElement.dataset.guestUrl
        });
    }

    // Guest save and journey buttons.
    document.addEventListener("click", event => {
        const saveButton = event.target.closest("[data-guest-save]");
        const journeyButton = event.target.closest("[data-guest-journey]");
        const deleteButton = event.target.closest("[data-guest-delete-annotation]");

        if (saveButton) {
            const item = {
                id: saveButton.dataset.guestId,
                title: saveButton.dataset.guestTitle,
                url: saveButton.dataset.guestUrl
            };

            const saved = toggleSavedArticle(item);
            saveButton.textContent = saved ? "✓ Saved" : "♧ Save";
        }

        if (journeyButton) {
            const title = prompt("Enter a name for your journey:");

            if (title && title.trim()) {
                createJourney(title.trim(), {
                    id: journeyButton.dataset.guestId,
                    title: journeyButton.dataset.guestTitle,
                    url: journeyButton.dataset.guestUrl
                });

                alert("Article added to your guest journey.");
            }
        }

        if (deleteButton) {
            deleteAnnotation(deleteButton.dataset.guestDeleteAnnotation);
            renderGuestAnnotations();
        }
    });

    // Create a journey from the article overview form.
    document.querySelectorAll("[data-guest-journey-form]").forEach(form => {
        form.addEventListener("submit", event => {
            event.preventDefault();

            const input = form.querySelector("[name='guest_journey_title']");
            const title = input.value.trim();

            if (!title) {
                alert("Enter a name for your journey.");
                return;
            }

            createJourney(title, {
                id: form.dataset.guestId,
                title: form.dataset.guestTitle,
                url: form.dataset.guestUrl
            });

            input.value = "";
            alert("Your journey has been created and the article added.");
        });
    });

    // Guest annotations are stored only in localStorage.
    document.querySelectorAll("[data-guest-annotation-form]").forEach(form => {
        form.addEventListener("submit", event => {
            event.preventDefault();

            const selectedText = form.querySelector("[name='selected_text']").value.trim();
            const note = form.querySelector("[name='note']").value.trim();
            const type = form.querySelector("[name='annotation_type']").value;

            if (!selectedText && !note) {
                alert("Select a passage or write a note first.");
                return;
            }

            if ((type === "highlight" || type === "underline") && !selectedText) {
                alert("Select a passage before saving this mark.");
                return;
            }

            saveAnnotation(form.dataset.guestArticleId, {
                type,
                selectedText,
                note
            });

            form.reset();
            form.querySelector("[name='annotation_type']").value = "note";
            renderGuestAnnotations();

            alert("Your annotation has been saved on this device.");
        });
    });

    function renderGuestAnnotations() {
        const container = document.getElementById("guest-annotation-list");
        if (!container) return;

        container.replaceChildren();

        const annotations = getAnnotations(container.dataset.articleId);

        annotations.forEach(annotation => {
            const card = createElement("div", "", `annotation-card ${annotation.type}`);

            if (annotation.selectedText) {
                card.appendChild(createElement("div", `“${annotation.selectedText}”`));
            }

            if (annotation.note) {
                card.appendChild(createElement("p", annotation.note));
            }

            const remove = createElement("button", "Delete", "annotation-delete");
            remove.type = "button";
            remove.dataset.guestDeleteAnnotation = annotation.id;

            card.appendChild(remove);
            container.appendChild(card);
        });

        if (!annotations.length) {
            container.textContent = "Nothing here yet.";
        }
    }

    window.RabbitHoleGuest = {
        profile,
        getData,
        getAnnotations,
        renderDashboard,
        updateProfile
    };

    renderGuestAnnotations();
    renderDashboard();
})();
