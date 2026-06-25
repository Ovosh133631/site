let currentAction = "";

document.addEventListener("DOMContentLoaded", loadUsers);

document.getElementById("logoutBtn").addEventListener("click", async () => {
    await fetch("/api/logout", { method: "POST" });
    window.location.href = "/login";
});

async function loadUsers() {
    const tbody = document.getElementById("usersBody");
    try {
        const res = await fetch("/api/users");
        const data = await res.json();
        if (data.status !== "ok") {
            window.location.href = "/login";
            return;
        }
        if (data.users.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#666;">Нет пользователей</td></tr>';
            return;
        }
        tbody.innerHTML = data.users.map(u => `
            <tr>
                <td><code>${escHtml(u.hwid)}</code></td>
                <td><span class="badge ${u.subscription_active ? 'badge-active' : 'badge-inactive'}">${u.subscription_active ? 'Активна' : 'Нет'}</span></td>
                <td><span class="badge ${u.banned ? 'badge-banned' : 'badge-ok'}">${u.banned ? 'Забанен' : 'ОК'}</span></td>
                <td>${u.created_at || '-'}</td>
            </tr>
        `).join("");
    } catch {
        tbody.innerHTML = '<tr><td colspan="4" style="color:#ff4c4c;">Ошибка загрузки</td></tr>';
    }
}

function openModal(action) {
    currentAction = action;
    const modal = document.getElementById("modal");
    const title = document.getElementById("modalTitle");
    const input = document.getElementById("modalInput");
    const confirmBtn = document.getElementById("modalConfirm");
    const msg = document.getElementById("modalMsg");

    input.value = "";
    msg.style.display = "none";

    const titles = {
        ban: "Забанить юзера",
        grant: "Выдать подписку",
        revoke: "Удалить подписку",
        delete: "Удалить юзера"
    };
    const btnTexts = {
        ban: "Забанить",
        grant: "Добавить",
        revoke: "Удалить",
        delete: "Удалить"
    };

    title.textContent = titles[action];
    confirmBtn.textContent = btnTexts[action];
    modal.style.display = "flex";
    input.focus();
}

function closeModal() {
    document.getElementById("modal").style.display = "none";
}

document.getElementById("modalConfirm").addEventListener("click", async () => {
    const hwid = document.getElementById("modalInput").value.trim();
    const msg = document.getElementById("modalMsg");
    if (!hwid) {
        msg.style.display = "block";
        msg.className = "modal-msg msg-error";
        msg.textContent = "Введите HWID";
        return;
    }

    const endpoints = {
        ban: "/api/ban",
        grant: "/api/grant",
        revoke: "/api/revoke",
        delete: "/api/delete"
    };

    try {
        const res = await fetch(endpoints[currentAction], {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ hwid })
        });
        const data = await res.json();
        msg.style.display = "block";
        if (data.status === "ok") {
            msg.className = "modal-msg msg-ok";
            msg.textContent = data.message;
            loadUsers();
            setTimeout(closeModal, 1500);
        } else {
            msg.className = "modal-msg msg-error";
            msg.textContent = data.message || "Ошибка";
        }
    } catch {
        msg.style.display = "block";
        msg.className = "modal-msg msg-error";
        msg.textContent = "Сервер недоступен";
    }
});

document.getElementById("modal").addEventListener("click", (e) => {
    if (e.target.id === "modal") closeModal();
});

function escHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}
