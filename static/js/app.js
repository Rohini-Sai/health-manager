(() => {
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

    // Toast notifications
    function showToast(message, isError = false) {
        const container = document.getElementById("toastContainer");
        if (!container) return;
        const el = document.createElement("div");
        el.className = isError ? "toast toast-error" : "toast";
        el.textContent = message;
        container.appendChild(el);
        setTimeout(() => {
            el.style.opacity = "0";
            el.style.transition = "opacity 0.25s ease";
            setTimeout(() => el.remove(), 260);
        }, 3200);
    }

    // Dismissible flash messages
    document.querySelectorAll(".flash-close").forEach((btn) => {
        btn.addEventListener("click", () => {
            btn.closest(".flash")?.remove();
        });
    });

    // Mobile sidebar toggle
    const sidebar = document.getElementById("sidebar");
    const backdrop = document.getElementById("sidebarBackdrop");
    const menuToggle = document.getElementById("menuToggle");

    function closeSidebar() {
        sidebar?.classList.remove("open");
        backdrop?.classList.remove("open");
    }

    menuToggle?.addEventListener("click", () => {
        sidebar?.classList.toggle("open");
        backdrop?.classList.toggle("open");
    });

    backdrop?.addEventListener("click", closeSidebar);

    // HiDPI canvas helper
    function prepareCanvas(canvas) {
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.getBoundingClientRect();
        const width = Math.max(rect.width, 10);
        const height = Math.max(rect.height, 10);
        if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
            canvas.width = Math.round(width * dpr);
            canvas.height = Math.round(height * dpr);
        }
        const ctx = canvas.getContext("2d");
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        return { ctx, width, height };
    }

    // 1) Health in Motion Banner Animation (Dashboard)
    const healthCanvas = document.getElementById("healthMotionCanvas");
    if (healthCanvas) {
        let phase = 0;

        function drawHealthMotion() {
            const { ctx, width, height } = prepareCanvas(healthCanvas);
            ctx.clearRect(0, 0, width, height);
            ctx.fillStyle = "#E7EFDF";
            ctx.fillRect(0, 0, width, height);

            const mid = height / 2;
            const heartX = Math.min(78, width * 0.14);
            const pulse = 1 + 0.13 * Math.max(0, Math.sin(phase * 1.7));
            const heartSize = Math.round(42 * pulse);

            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillStyle = "#D96B78";
            ctx.font = `bold ${heartSize}px Arial, sans-serif`;
            ctx.fillText("♥", heartX, mid + 2);

            ctx.fillStyle = "#648263";
            ctx.font = "bold 9px Arial, sans-serif";
            ctx.fillText("HEALTH IN MOTION", heartX, 16);
            ctx.fillStyle = "#718775";
            ctx.font = "10px Arial, sans-serif";
            ctx.fillText("A little care every day", heartX, height - 13);

            // ECG line + moving highlight dot
            const left = heartX + 66;
            const right = width > 420 ? width - 135 : width - 20;
            const span = Math.max(80, right - left);

            if (right > left + 40) {
                ctx.beginPath();
                ctx.moveTo(left, mid);
                ctx.lineTo(left + span * 0.22, mid);
                ctx.lineTo(left + span * 0.29, mid - 13);
                ctx.lineTo(left + span * 0.34, mid + 22);
                ctx.lineTo(left + span * 0.40, mid - 34);
                ctx.lineTo(left + span * 0.46, mid);
                ctx.lineTo(right, mid);
                ctx.strokeStyle = "#7D9A7A";
                ctx.lineWidth = 3;
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.stroke();

                const dotX = left + ((phase * 26) % span);
                ctx.beginPath();
                ctx.arc(dotX, mid, 5.5, 0, Math.PI * 2);
                ctx.fillStyle = "#D96B78";
                ctx.fill();
            }

            // Right water drop & leaf motif (hide on very narrow viewports)
            if (width > 420) {
                const motifX = width - 86;
                const dropY = mid - 6 + Math.sin(phase * 1.25) * 8;

                ctx.beginPath();
                ctx.moveTo(motifX, dropY - 21);
                ctx.bezierCurveTo(motifX - 16, dropY - 2, motifX - 16, dropY + 14, motifX, dropY + 17);
                ctx.bezierCurveTo(motifX + 16, dropY + 14, motifX + 16, dropY - 2, motifX, dropY - 21);
                ctx.closePath();
                ctx.fillStyle = "#63B6C5";
                ctx.fill();
                ctx.strokeStyle = "#378D9D";
                ctx.lineWidth = 1.2;
                ctx.stroke();

                const rippleW = 13 + 5 * (0.5 + 0.5 * Math.sin(phase * 1.6));
                ctx.beginPath();
                ctx.ellipse(motifX, mid + 24, rippleW, 4, 0, 0, Math.PI, true);
                ctx.strokeStyle = "#79B9C1";
                ctx.lineWidth = 2;
                ctx.stroke();

                // Swaying leaf
                const leafX = width - 42;
                const leafY = mid + Math.sin(phase * 0.8) * 5;
                const sway = Math.sin(phase * 0.8) * 7;
                ctx.beginPath();
                ctx.moveTo(leafX, leafY + 4);
                ctx.quadraticCurveTo(leafX - 20 + sway, leafY - 12, leafX - 3 + sway, leafY - 27);
                ctx.quadraticCurveTo(leafX + 14, leafY - 12, leafX, leafY + 4);
                ctx.closePath();
                ctx.fillStyle = "#83A96F";
                ctx.fill();
                ctx.strokeStyle = "#527A55";
                ctx.lineWidth = 1.2;
                ctx.stroke();

                ctx.beginPath();
                ctx.moveTo(leafX - 1, leafY);
                ctx.lineTo(leafX - 6 + sway * 0.7, leafY - 16);
                ctx.strokeStyle = "#E7EFDF";
                ctx.lineWidth = 2;
                ctx.stroke();

                ctx.fillStyle = "#718775";
                ctx.font = "bold 8.5px Arial, sans-serif";
                ctx.fillText("HYDRATE  •  GROW", width - 64, height - 13);
            }

            phase += 0.065;
            requestAnimationFrame(drawHealthMotion);
        }

        requestAnimationFrame(drawHealthMotion);
    }

    // 2) Animated Walking Figure (Dashboard & Step Counter)
    const walkerCanvas = document.getElementById("walkerCanvas");
    if (walkerCanvas) {
        let walkPhase = 0;

        function drawWalker() {
            const { ctx, width, height } = prepareCanvas(walkerCanvas);
            ctx.clearRect(0, 0, width, height);
            ctx.fillStyle = "#F7F8F1";
            ctx.fillRect(0, 0, width, height);

            const swing = Math.sin(walkPhase) * 23;
            const bounce = Math.abs(Math.sin(walkPhase)) * 4;
            const cx = width / 2;
            const cy = 65 + bounce;

            // Ground
            ctx.beginPath();
            ctx.moveTo(22, 127);
            ctx.lineTo(width - 22, 127);
            ctx.strokeStyle = "#C7D6C1";
            ctx.lineWidth = 3;
            ctx.stroke();

            // Moving footsteps
            ctx.fillStyle = "#B6C9AF";
            for (let i = 0; i < 3; i++) {
                const x = 35 + ((i * 72 + walkPhase * 18) % (width - 55));
                ctx.beginPath();
                ctx.ellipse(x + 5, 118, 5, 2.3, 0, 0, Math.PI * 2);
                ctx.fill();
            }

            // Head
            ctx.beginPath();
            ctx.arc(cx, cy - 34, 13, 0, Math.PI * 2);
            ctx.fillStyle = "#D7A77D";
            ctx.fill();
            ctx.strokeStyle = "#A97957";
            ctx.lineWidth = 2;
            ctx.stroke();

            // Legs
            ctx.strokeStyle = "#6D8066";
            ctx.lineWidth = 7;
            ctx.lineCap = "round";
            ctx.beginPath();
            ctx.moveTo(cx, cy + 22);
            ctx.lineTo(cx - 14 + swing, cy + 56);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(cx, cy + 22);
            ctx.lineTo(cx + 14 - swing, cy + 56);
            ctx.stroke();

            // Torso
            ctx.strokeStyle = "#527A55";
            ctx.lineWidth = 10;
            ctx.beginPath();
            ctx.moveTo(cx, cy - 20);
            ctx.lineTo(cx, cy + 23);
            ctx.stroke();

            // Arms
            ctx.lineWidth = 6;
            ctx.beginPath();
            ctx.moveTo(cx, cy - 8);
            ctx.lineTo(cx - 22 - swing * 0.35, cy + 12);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(cx, cy - 8);
            ctx.lineTo(cx + 22 + swing * 0.35, cy + 10);
            ctx.stroke();

            ctx.fillStyle = "#648263";
            ctx.font = "bold 10px Arial, sans-serif";
            ctx.textAlign = "center";
            ctx.fillText("KEEP MOVING", cx, 14);

            walkPhase += 0.055;
            requestAnimationFrame(drawWalker);
        }

        requestAnimationFrame(drawWalker);
    }

    // 3) Weekly Steps Bar Chart (Step Counter Page)
    const weeklyCanvas = document.getElementById("weeklyStepsCanvas");
    let weeklyData = [];

    if (weeklyCanvas) {
        try {
            weeklyData = JSON.parse(weeklyCanvas.dataset.steps || "[]");
        } catch {
            weeklyData = [];
        }
    }

    function drawWeeklyChart(data = weeklyData) {
        if (!weeklyCanvas || !data.length) return;
        const { ctx, width, height } = prepareCanvas(weeklyCanvas);
        ctx.clearRect(0, 0, width, height);

        const left = 26;
        const right = width - 20;
        const top = 28;
        const bottom = height - 38;
        const maxSteps = Math.max(1000, ...data.map((d) => d.steps));
        const scaleMax = Math.max(1000, Math.ceil(maxSteps / 1000) * 1000);

        // Baseline
        ctx.beginPath();
        ctx.moveTo(left, bottom);
        ctx.lineTo(right, bottom);
        ctx.strokeStyle = "#DCE6D8";
        ctx.lineWidth = 2;
        ctx.stroke();

        const slot = (right - left) / data.length;
        const barWidth = Math.min(44, slot * 0.56);

        data.forEach((item, index) => {
            const center = left + slot * (index + 0.5);
            const barHeight = (item.steps / scaleMax) * (bottom - top);
            const yTop = bottom - barHeight;
            ctx.fillStyle = index === data.length - 1 ? "#527A55" : "#A9C3A3";

            if (barHeight > 0) {
                const r = Math.min(6, barHeight / 2, barWidth / 2);
                ctx.beginPath();
                ctx.moveTo(center - barWidth / 2, bottom);
                ctx.lineTo(center - barWidth / 2, yTop + r);
                ctx.quadraticCurveTo(center - barWidth / 2, yTop, center - barWidth / 2 + r, yTop);
                ctx.lineTo(center + barWidth / 2 - r, yTop);
                ctx.quadraticCurveTo(center + barWidth / 2, yTop, center + barWidth / 2, yTop + r);
                ctx.lineTo(center + barWidth / 2, bottom);
                ctx.closePath();
                ctx.fill();
            }

            ctx.textAlign = "center";
            ctx.fillStyle = "#526653";
            ctx.font = "bold 11px Arial, sans-serif";
            ctx.fillText(item.steps.toLocaleString(), center, Math.max(top - 8, yTop - 9));

            ctx.fillStyle = "#718775";
            ctx.font = "12px Arial, sans-serif";
            ctx.fillText(item.day, center, bottom + 22);
        });
    }

    if (weeklyCanvas) {
        drawWeeklyChart();
        window.addEventListener("resize", () => drawWeeklyChart());
    }

    // 4) Live Step Counter Actions
    const stepValueEl = document.getElementById("stepValue");
    const stepInputEl = document.getElementById("stepAddInput");
    const stepAddBtn = document.getElementById("stepAddBtn");
    const stepPlus500Btn = document.getElementById("stepPlus500Btn");
    const stepResetBtn = document.getElementById("stepResetBtn");

    async function sendStepAdd(amount) {
        try {
            const response = await fetch("/api/steps/add", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": csrfToken,
                },
                body: JSON.stringify({ amount }),
            });
            const data = await response.json();
            if (!response.ok || !data.ok) {
                showToast(data.error || "Enter a whole number between 1 and 100000.", true);
                return;
            }
            if (stepValueEl) {
                stepValueEl.textContent = Number(data.today_steps).toLocaleString();
            }
            if (data.weekly_steps) {
                weeklyData = data.weekly_steps;
                drawWeeklyChart(weeklyData);
            }
            showToast(`Added ${Number(amount).toLocaleString()} steps!`);
        } catch {
            showToast("Unable to update steps right now.", true);
        }
    }

    stepAddBtn?.addEventListener("click", () => {
        const value = (stepInputEl?.value || "").trim();
        sendStepAdd(value);
        if (stepInputEl) stepInputEl.value = "";
    });

    stepInputEl?.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            stepAddBtn?.click();
        }
    });

    stepPlus500Btn?.addEventListener("click", () => sendStepAdd(500));

    stepResetBtn?.addEventListener("click", async () => {
        if (!window.confirm("Set today's step count back to zero?")) {
            return;
        }
        try {
            const response = await fetch("/api/steps/reset", {
                method: "POST",
                headers: { "X-CSRF-Token": csrfToken },
            });
            const data = await response.json();
            if (response.ok && data.ok) {
                if (stepValueEl) stepValueEl.textContent = "0";
                if (data.weekly_steps) {
                    weeklyData = data.weekly_steps;
                    drawWeeklyChart(weeklyData);
                }
                showToast("Today's step count has been reset.");
            }
        } catch {
            showToast("Unable to reset steps right now.", true);
        }
    });

    // 5) Medicine Reminder Polling (every 15s while logged in)
    const reminderModal = document.getElementById("reminderModal");
    const reminderList = document.getElementById("reminderModalList");
    const reminderCloseBtn = document.getElementById("reminderModalClose");

    reminderCloseBtn?.addEventListener("click", () => {
        reminderModal?.classList.remove("open");
    });

    async function checkDueReminders() {
        if (!reminderModal) return;
        try {
            const response = await fetch("/api/reminders/due");
            if (!response.ok) return;
            const data = await response.json();
            if (!data.due || !data.due.length) return;

            if (reminderList) {
                reminderList.innerHTML = "";
                data.due.forEach((item) => {
                    const li = document.createElement("li");
                    li.textContent = `${item.medicine_name} — scheduled for ${item.reminder_at}`;
                    reminderList.appendChild(li);
                });
            }
            reminderModal.classList.add("open");

            if ("Notification" in window && Notification.permission === "granted") {
                const body = data.due
                    .map((item) => `${item.medicine_name} (${item.reminder_at})`)
                    .join("\n");
                new Notification("Medicine Reminder", { body });
            }
        } catch {
            // Silent retry on next interval
        }
    }

    if (reminderModal) {
        checkDueReminders();
        setInterval(checkDueReminders, 15000);
    }

    // Optional browser notification permission toggle on Medicine page
    const notifyBtn = document.getElementById("enableBrowserNotifyBtn");
    if (notifyBtn && "Notification" in window) {
        const updateNotifyBtn = () => {
            if (Notification.permission === "granted") {
                notifyBtn.textContent = "Browser Alerts Enabled";
                notifyBtn.disabled = true;
            }
        };
        updateNotifyBtn();
        notifyBtn.addEventListener("click", async () => {
            const result = await Notification.requestPermission();
            if (result === "granted") {
                updateNotifyBtn();
                showToast("Browser notifications enabled.");
            } else {
                showToast("In-page reminder alerts will still appear while open.");
            }
        });
    } else if (notifyBtn) {
        notifyBtn.style.display = "none";
    }
})();
