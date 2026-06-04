// =====================
// 菜单折叠功能
// =====================

function toggleMenu(id) {
    const menu = document.getElementById(id);

    const isHidden = window.getComputedStyle(menu).display === "none";

    menu.style.display = isHidden ? "block" : "none";
}


// =====================
// GPU粒子背景动画（如果页面有 canvas 才生效）
// =====================

const canvas = document.getElementById("gpuCanvas");

if (canvas) {

    const ctx = canvas.getContext("2d");

    let w = canvas.width = window.innerWidth;
    let h = canvas.height = window.innerHeight;

    const COUNT = 120;
    let nodes = [];

    function init() {
        nodes = [];

        for (let i = 0; i < COUNT; i++) {
            nodes.push({
                x: Math.random() * w,
                y: Math.random() * h,
                vx: (Math.random() - 0.5) * 0.6,
                vy: (Math.random() - 0.5) * 0.6
            });
        }
    }

    function draw() {
        ctx.clearRect(0, 0, w, h);

        ctx.shadowBlur = 6;
        ctx.shadowColor = "rgba(0,234,255,0.6)";

        for (let n of nodes) {

            n.x += n.vx;
            n.y += n.vy;

            if (n.x < 0 || n.x > w) n.vx *= -1;
            if (n.y < 0 || n.y > h) n.vy *= -1;

            ctx.beginPath();
            ctx.arc(n.x, n.y, 1.6, 0, Math.PI * 2);

            ctx.fillStyle = "rgba(0,234,255,0.85)";
            ctx.fill();
        }

        requestAnimationFrame(draw);
    }

    init();
    draw();

    window.addEventListener("resize", () => {
        w = canvas.width = window.innerWidth;
        h = canvas.height = window.innerHeight;
        init();
    });
}


// =====================
// mock log（如果存在 log 容器才运行）
// =====================

const log = document.getElementById("log");

if (log) {
    function addLog() {
        const item = document.createElement("div");
        item.textContent = "[GPU] task executed / node sync OK";

        log.prepend(item);

        if (log.children.length > 20) {
            log.removeChild(log.lastChild);
        }
    }

    setInterval(addLog, 800);
}
