const canvas = document.getElementById("networkCanvas");
const ctx = canvas.getContext("2d");

let w = canvas.width = window.innerWidth;
let h = canvas.height = window.innerHeight;

const NODE_COUNT = 160;
let nodes = [];

// =========================
// 鼠标 = 引力核心
// =========================
const mouse = {
    x: w / 2,
    y: h / 2,
    down: false
};

window.addEventListener("mousemove", (e) => {
    mouse.x = e.clientX;
    mouse.y = e.clientY;
});

window.addEventListener("mousedown", () => mouse.down = true);
window.addEventListener("mouseup", () => mouse.down = false);

// =========================
// 初始化节点
// =========================
function initNodes() {
    nodes = [];

    for (let i = 0; i < NODE_COUNT; i++) {
        nodes.push({
            x: Math.random() * w,
            y: Math.random() * h,

            vx: 0,
            vy: 0,

            load: Math.random(),
            heat: Math.random(),

            baseX: Math.random() * w,
            baseY: Math.random() * h
        });
    }
}

// =========================
// GPU负载颜色
// =========================
function getColor(load) {
    if (load > 0.75) return { r: 255, g: 60, b: 60 };
    if (load > 0.45) return { r: 255, g: 190, b: 60 };
    return { r: 0, g: 234, b: 255 };
}

// =========================
// 鼠标旋涡场（核心升级）
// =========================
function applyMouseField(n) {

    const dx = n.x - mouse.x;
    const dy = n.y - mouse.y;

    const dist = Math.sqrt(dx * dx + dy * dy);
    const maxR = mouse.down ? 260 : 180;

    if (dist < maxR) {

        const force = (maxR - dist) / maxR;
        const angle = Math.atan2(dy, dx);

        // 旋涡力（关键）
        const swirl = mouse.down ? 1 : -1;

        n.vx += Math.cos(angle + swirl * 1.2) * force * 0.9;
        n.vy += Math.sin(angle + swirl * 1.2) * force * 0.9;

        // 热量增加
        n.heat += force * 0.05;
    }
}

// =========================
// 回归力（稳定系统）
// =========================
function applyBaseForce(n) {

    n.vx += (n.baseX - n.x) * 0.0006;
    n.vy += (n.baseY - n.y) * 0.0006;
}

// =========================
// 热扩散（节点之间传播负载）
// =========================
function heatDiffusion() {

    for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {

            const a = nodes[i];
            const b = nodes[j];

            const dx = a.x - b.x;
            const dy = a.y - b.y;
            const dist = dx * dx + dy * dy;

            if (dist < 6000) {
                const transfer = (a.heat - b.heat) * 0.002;

                a.heat -= transfer;
                b.heat += transfer;
            }
        }
    }
}

// =========================
// 节点绘制（强化发光）
// =========================
function drawNode(n) {

    const c = getColor(n.load);

    const size = 1.2 + n.heat * 2.2;

    ctx.beginPath();

    ctx.shadowBlur = 18;
    ctx.shadowColor = `rgba(${c.r},${c.g},${c.b},0.85)`;

    ctx.fillStyle = `rgba(${c.r},${c.g},${c.b},1)`;

    ctx.arc(n.x, n.y, size, 0, Math.PI * 2);
    ctx.fill();

    ctx.shadowBlur = 0;
}

// =========================
// GPU拓扑连线
// =========================
function drawLinks() {

    for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {

            const a = nodes[i];
            const b = nodes[j];

            const dx = a.x - b.x;
            const dy = a.y - b.y;
            const dist = dx * dx + dy * dy;

            if (dist < 9500) {

                const alpha = 1 - dist / 9500;

                ctx.beginPath();
                ctx.strokeStyle = `rgba(0, 234, 255, ${alpha * 0.16})`;
                ctx.lineWidth = 1;

                ctx.moveTo(a.x, a.y);
                ctx.lineTo(b.x, b.y);
                ctx.stroke();
            }
        }
    }
}

// =========================
// 更新系统（核心）
// =========================
function update() {

    heatDiffusion();

    for (let n of nodes) {

        // 热量衰减
        n.heat *= 0.98;
        n.load = Math.min(1, n.heat);

        applyMouseField(n);
        applyBaseForce(n);

        // 阻尼系统（防爆炸）
        n.vx *= 0.92;
        n.vy *= 0.92;

        n.x += n.vx;
        n.y += n.vy;

        // 边界
        if (n.x < 0 || n.x > w) n.vx *= -1;
        if (n.y < 0 || n.y > h) n.vy *= -1;

        drawNode(n);
    }
}

// =========================
// 主循环
// =========================
function animate() {

    ctx.clearRect(0, 0, w, h);

    drawLinks();
    update();

    requestAnimationFrame(animate);
}

// =========================
// resize
// =========================
window.addEventListener("resize", () => {
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
    initNodes();
});

// =========================
// start
// =========================
initNodes();
animate();
