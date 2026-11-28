
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-topic-map]").forEach(createTopicMap);

    document.querySelectorAll("[data-demo-action]").forEach((button) => {
        button.addEventListener("click", () => {
            alert(button.dataset.demoAction);
        });
    });

    document.querySelectorAll("[data-expand-map]").forEach((button) => {
        button.addEventListener("click", () => {
            const panel = button.closest(".map-panel");
            if (!panel) return;

            const expanded = panel.classList.toggle("map-expanded");
            button.textContent = expanded ? "× Close map" : "⛶ Expand";
            button.setAttribute("aria-expanded", String(expanded));
        });
    });
});

function createTopicMap(container) {
    const svg = container.querySelector("svg");
    if (!svg) return;

    let data;

    try {
        data = JSON.parse(container.dataset.mapData);
    } catch (error) {
        console.error("Could not read topic map data:", error);
        return;
    }

    const nodes = data.nodes || [];
    const edges = data.edges || [];
    const currentId = container.dataset.currentTopic;

    const width = 520;
    const height = 420;
    const centerX = width / 2;
    const centerY = height / 2;
    const radiusX = 175;
    const radiusY = 145;

    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
    svg.replaceChildren();

    const NS = "http://www.w3.org/2000/svg";

    function element(tag, attributes = {}) {
        const node = document.createElementNS(NS, tag);
        Object.entries(attributes).forEach(([key, value]) => {
            node.setAttribute(key, String(value));
        });
        return node;
    }

    function addText(x, y, text, attributes = {}) {
        const textNode = element("text", {
            x,
            y,
            "text-anchor": "middle",
            ...attributes,
        });
        textNode.textContent = text;
        svg.appendChild(textNode);
        return textNode;
    }

    const positions = new Map();
    const currentIndex = Math.max(
        nodes.findIndex((node) => node.id === currentId),
        0
    );

    const orderedNodes = [
        ...nodes.slice(currentIndex),
        ...nodes.slice(0, currentIndex),
    ];

    orderedNodes.forEach((node, index) => {
        if (node.id === currentId) {
            positions.set(node.id, { x: centerX, y: centerY });
            return;
        }

        const otherNodes = orderedNodes.filter(
            (item) => item.id !== currentId
        );
        const indexAmongOthers = otherNodes.findIndex(
            (item) => item.id === node.id
        );
        const angle =
            (2 * Math.PI * indexAmongOthers) / Math.max(otherNodes.length, 1)
            - Math.PI / 2;

        positions.set(node.id, {
            x: centerX + radiusX * Math.cos(angle),
            y: centerY + radiusY * Math.sin(angle),
        });
    });

    // Faint guide rings.
    [70, 120, 175].forEach((radius) => {
        svg.appendChild(element("circle", {
            cx: centerX,
            cy: centerY,
            r: radius,
            class: "graph-guide-ring",
        }));
    });

    // Connections between topics.
    edges.forEach((edge) => {
        const source = positions.get(edge.source);
        const target = positions.get(edge.target);
        if (!source || !target) return;

        svg.appendChild(element("line", {
            x1: source.x,
            y1: source.y,
            x2: target.x,
            y2: target.y,
            class: "graph-edge",
        }));
    });

    // Clickable topic nodes.
    nodes.forEach((node) => {
        const position = positions.get(node.id);
        if (!position) return;

        const isCurrent = node.id === currentId;
        const group = element("g", {
            class: `graph-node${isCurrent ? " is-current" : ""}`,
            tabindex: "0",
            role: "link",
            "aria-label": `Explore ${node.label}`,
        });

        if (isCurrent) {
            group.appendChild(element("circle", {
                cx: position.x,
                cy: position.y,
                r: 28,
                class: "graph-node-halo",
            }));
        }

        group.appendChild(element("circle", {
            cx: position.x,
            cy: position.y,
            r: isCurrent ? 17 : 10,
            fill: node.color,
            class: "graph-node-circle",
        }));

        if (isCurrent) {
            group.appendChild(element("circle", {
                cx: position.x,
                cy: position.y,
                r: 6,
                class: "graph-node-core",
            }));
        }

        const labelY = position.y + (isCurrent ? 34 : 22);
        const words = node.label.split(" ");
        const lines = [];

        let line = "";
        words.forEach((word) => {
            const next = line ? `${line} ${word}` : word;
            if (next.length > 17 && line) {
                lines.push(line);
                line = word;
            } else {
                line = next;
            }
        });
        if (line) lines.push(line);

        const label = element("text", {
            x: position.x,
            y: labelY,
            "text-anchor": "middle",
            class: `graph-node-label${isCurrent ? " current-label" : ""}`,
        });

        lines.slice(0, 3).forEach((text, index) => {
            const span = element("tspan", {
                x: position.x,
                dy: index === 0 ? 0 : 11,
            });
            span.textContent = text;
            label.appendChild(span);
        });

        group.appendChild(label);

        const openTopic = () => {
            window.location.href = `/topic/${encodeURIComponent(node.id)}`;
        };

        group.addEventListener("click", openTopic);
        group.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                openTopic();
            }
        });

        svg.appendChild(group);
    });

    const selected = container
        .closest(".map-card, .map-panel")
        ?.querySelector(".map-selected");

    if (selected) {
        const currentNode = nodes.find((node) => node.id === currentId);
        if (currentNode) {
            selected.innerHTML = "";
            selected.append("Selected: ");

            const strong = document.createElement("strong");
            strong.textContent = currentNode.label;
            selected.appendChild(strong);
        }
    }
}
