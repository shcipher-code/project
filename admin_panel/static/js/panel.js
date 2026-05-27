let currentAdmin = null;
let currentUserData = null;
let charts = {};
let selectedPromoType = "balance";

const CHART_COLORS = {
  violet: "rgba(139, 92, 246, 0.7)",
  violetFill: "rgba(139, 92, 246, 0.15)",
  blue: "rgba(99, 102, 241, 0.7)",
  green: "rgba(34, 197, 94, 0.7)",
  amber: "rgba(245, 158, 11, 0.7)",
};

Chart.defaults.color = "#71717a";
Chart.defaults.borderColor = "rgba(255,255,255,0.06)";
Chart.defaults.font.family = "Inter, system-ui, sans-serif";

async function ensureAuth() {
  try {
    currentAdmin = await API.get("/api/auth/me");
    document.getElementById("admin-name").textContent = currentAdmin.username;
  } catch {
    window.location.href = "/";
  }
}

function showSection(id) {
  document.querySelectorAll(".section").forEach((el) => el.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach((el) => el.classList.remove("active"));
  document.getElementById(id)?.classList.add("active");
  document.querySelector(`[data-section="${id}"]`)?.classList.add("active");
  iconsRefresh();
}

function destroyCharts() {
  Object.values(charts).forEach((c) => c?.destroy());
  charts = {};
}

function buildLineChart(canvasId, labels, data, label, integerY = false) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  if (charts[canvasId]) charts[canvasId].destroy();
  charts[canvasId] = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label,
        data,
        borderColor: CHART_COLORS.violet,
        backgroundColor: CHART_COLORS.violetFill,
        fill: true,
        tension: 0.35,
        pointRadius: 3,
        pointHoverRadius: 5,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: { legend: { display: false } },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: "rgba(255,255,255,0.04)" },
          ticks: integerY
            ? { stepSize: 1, precision: 0, callback: (v) => (Number.isInteger(v) ? v : "") }
            : {},
        },
        x: { grid: { display: false } },
      },
    },
  });
}

function buildDoughnutChart(canvasId, labels, data) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  if (charts[canvasId]) charts[canvasId].destroy();
  charts[canvasId] = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: [
          CHART_COLORS.violet,
          CHART_COLORS.blue,
          CHART_COLORS.green,
          CHART_COLORS.amber,
          "rgba(161, 161, 170, 0.5)",
        ],
        borderWidth: 0,
      }],
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "bottom", labels: { boxWidth: 10, padding: 12 } } },
    },
  });
}

async function loadDashboard() {
  const [stats, chartData] = await Promise.all([
    API.get("/api/dashboard/stats"),
    API.get("/api/dashboard/charts"),
  ]);

  const metrics = [
    { icon: "users", label: "Пользователей", value: stats.users_count, cls: "" },
    { icon: "wifi", label: "Активных подписок", value: stats.active_subs, cls: "accent-green" },
    { icon: "wallet", label: "Выручка сегодня", value: formatMoney(stats.revenue_today), cls: "accent-blue" },
    { icon: "calendar", label: "Выручка за месяц", value: formatMoney(stats.revenue_month), cls: "accent-blue" },
    { icon: "user-plus", label: "Новых сегодня", value: stats.new_users_today, cls: "" },
    { icon: "trending-up", label: "Новых за 7 дней", value: stats.new_users_week, cls: "" },
    { icon: "shopping-cart", label: "Заказов сегодня", value: stats.orders_today, cls: "accent-amber" },
    { icon: "ticket", label: "Активных промо", value: stats.active_promos, cls: "" },
    { icon: "ban", label: "Заблокировано", value: stats.banned_users, cls: "" },
    { icon: "coins", label: "Сумма балансов", value: formatMoney(stats.total_balance), cls: "" },
  ];

  document.getElementById("dashboard-metrics").innerHTML = metrics
    .map(
      (m) => `
    <div class="metric-card ${m.cls}">
      <div class="metric-icon"><i data-lucide="${m.icon}"></i></div>
      <div class="metric-value">${m.value}</div>
      <div class="metric-label">${m.label}</div>
    </div>`
    )
    .join("");

  const regLabels = chartData.registrations.map((r) => r.day.slice(5));
  const regData = chartData.registrations.map((r) => Math.max(0, Math.round(Number(r.count) || 0)));
  buildLineChart("chart-registrations", regLabels, regData, "Регистрации", true);

  const revLabels = chartData.revenue.map((r) => r.day.slice(5));
  const revData = chartData.revenue.map((r) => Math.round(Number(r.amount) || 0));
  buildLineChart("chart-revenue", revLabels, revData, "₽", false);

  buildDoughnutChart(
    "chart-payments",
    chartData.payment_types.map((p) => p.label || p.type),
    chartData.payment_types.map((p) => p.count)
  );

  buildDoughnutChart(
    "chart-subs",
    chartData.subscriptions.map((s) => (s.status === "active" ? "Активные" : "Истекшие")),
    chartData.subscriptions.map((s) => s.count)
  );

  iconsRefresh();
}

async function loadUsers(q = "") {
  const params = new URLSearchParams({ limit: 50 });
  if (q) params.set("q", q);
  const data = await API.get("/api/users?" + params);
  const tbody = document.getElementById("users-tbody");
  if (!data.items.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-state">Ничего не найдено</td></tr>`;
    return;
  }
  tbody.innerHTML = data.items
    .map((u) => {
      const status = u.banned
        ? '<span class="badge badge-danger">бан</span>'
        : '<span class="badge badge-success">активен</span>';
      return `
    <tr>
      <td><span class="user-link" data-user="${u._id}">${u._id}</span></td>
      <td>${escapeHtml(u.full_name || "—")}</td>
      <td>@${escapeHtml(u.username || "—")}</td>
      <td>${formatMoney(u.balance)}</td>
      <td><span class="badge badge-violet">${u.role}</span></td>
      <td>${status}</td>
      <td><button class="btn btn-ghost btn-sm" data-edit="${u._id}"><i data-lucide="external-link"></i></button></td>
    </tr>`;
    })
    .join("");

  tbody.querySelectorAll("[data-user], [data-edit]").forEach((el) => {
    el.addEventListener("click", () => openUserDetail(el.dataset.user || el.dataset.edit));
  });
  iconsRefresh();
}

function switchUserTab(name) {
  document.querySelectorAll("#user-tabs .tab").forEach((t) => {
    t.classList.toggle("active", t.dataset.tab === name);
  });
  document.querySelectorAll("#section-user-detail .tab-panel").forEach((p) => {
    p.classList.toggle("active", p.id === `tab-${name}`);
  });
}

function fillUserForm(u) {
  document.getElementById("edit-user-id").value = u._id;
  document.getElementById("edit-role").value = u.role || "user";
  document.getElementById("edit-balance").value = u.balance != null ? Number(u.balance) : 0;
  document.getElementById("edit-referral").value = u.referal_precent != null ? Number(u.referal_precent) : 0;
  document.getElementById("edit-fullname").value = u.full_name || "";
  document.getElementById("edit-username").value = (u.username || "").replace(/^@/, "");
  document.getElementById("edit-banned").checked = !!u.banned;
}

async function loadUserSubs(userId) {
  const el = document.getElementById("user-subs-list");
  el.innerHTML = `<p class="empty-state">Загрузка…</p>`;
  try {
    const data = await API.get(`/api/users/${userId}/subs`);
    if (currentUserData) currentUserData.subs = data.items;
    renderSubs(data.items, userId);
  } catch (err) {
    el.innerHTML = `<p class="empty-state" style="color:var(--danger)">${escapeHtml(err.message)}</p>`;
  }
}

function renderSubs(subs, userId) {
  const el = document.getElementById("user-subs-list");
  if (!subs.length) {
    el.innerHTML = `<div class="empty-state"><i data-lucide="wifi-off"></i><p>Нет подписок</p></div>`;
    iconsRefresh();
    return;
  }
  const now = Date.now();
  el.innerHTML = subs
    .map((s) => {
      const expired = new Date(s.expire_at).getTime() < now;
      return `
    <div class="sub-card ${expired ? "expired" : ""}">
      <div class="sub-meta">
        <div><strong>UUID:</strong> <code>${escapeHtml(s.short_uuid)}</code></div>
        <div><strong>Устройств:</strong> ${s.device_count}</div>
        <div><strong>До:</strong> ${formatDate(s.expire_at)}</div>
        <div><strong>Ссылка:</strong> <a href="${escapeHtml(s.sub_link)}" target="_blank" rel="noopener">открыть</a></div>
        ${expired ? '<span class="badge badge-danger">истекла</span>' : '<span class="badge badge-success">активна</span>'}
      </div>
      <div class="sub-actions">
        <button class="btn btn-ghost btn-sm" data-sub-edit="${s._id}" data-user="${userId}"><i data-lucide="pencil"></i> Изменить</button>
        <button class="btn btn-danger btn-sm" data-sub-del="${s._id}" data-user="${userId}"><i data-lucide="trash-2"></i></button>
      </div>
    </div>`;
    })
    .join("");

  el.querySelectorAll("[data-sub-edit]").forEach((btn) => {
    btn.addEventListener("click", () => openSubModal(btn.dataset.subEdit, btn.dataset.user));
  });
  el.querySelectorAll("[data-sub-del]").forEach((btn) => {
    btn.addEventListener("click", () => deleteSub(btn.dataset.subDel, btn.dataset.user));
  });
  iconsRefresh();
}

async function openUserDetail(userId) {
  showSection("section-user-detail");
  const data = await API.get(`/api/users/${userId}`);
  currentUserData = data;
  const u = data.user;
  const initial = (u.full_name || "?")[0].toUpperCase();

  document.getElementById("user-hero").innerHTML = `
    <div class="user-avatar">${initial}</div>
    <div>
      <h2 style="font-size:1.25rem;font-weight:600">${escapeHtml(u.full_name || "Без имени")}</h2>
      <p style="color:var(--text-secondary);font-size:0.85rem">@${escapeHtml(u.username || "—")} · ID <code style="font-family:var(--mono)">${u._id}</code></p>
      <p style="margin-top:0.5rem;font-size:0.8rem;color:var(--muted)">
        Регистрация: ${formatDate(u.created_at)} · Рефералов: ${data.referrals_count}
        ${data.used_promocode ? ' · <span class="badge badge-muted">промокод использован</span>' : ""}
      </p>
    </div>`;

  fillUserForm(u);

  renderSubs(data.subs || [], userId);

  const PAYMENT_LABELS = {
    topup: "Пополнение баланса",
    sub: "Покупка подписки",
    device: "Покупка устройств",
    renewal: "Продление подписки",
    withdraft: "Вывод средств",
    referral: "Выплата за реферала",
  };

  document.getElementById("user-orders-tbody").innerHTML =
    data.orders.length === 0
      ? '<tr><td colspan="5" class="empty-state">Нет платежей</td></tr>'
      : data.orders
          .map((o) => {
            const typeLabel = PAYMENT_LABELS[o.payment_type] || o.payment_type;
            return `
      <tr>
        <td><code style="font-size:0.75rem">${escapeHtml((o.order_id || "").slice(0, 12))}…</code></td>
        <td><span class="badge">${escapeHtml(typeLabel)}</span></td>
        <td>${formatMoney(o.amount)}</td>
        <td>${escapeHtml(o.status)}</td>
        <td>${formatDate(o.created_at)}</td>
      </tr>`;
          })
          .join("");

  switchUserTab("profile");
  iconsRefresh();
}

function openSubModal(subId, userId) {
  const sub = currentUserData?.subs?.find((s) => String(s._id) === String(subId));
  if (!sub) return;
  document.getElementById("sub-edit-id").value = subId;
  document.getElementById("sub-edit-user-id").value = userId;
  document.getElementById("sub-edit-devices").value = sub.device_count;
  document.getElementById("sub-edit-expire").value = toLocalDatetimeInput(sub.expire_at);
  document.getElementById("sub-edit-link").value = sub.sub_link || "";
  document.getElementById("sub-modal").classList.add("open");
  iconsRefresh();
}

function closeSubModal() {
  document.getElementById("sub-modal").classList.remove("open");
}

async function deleteSub(subId, userId) {
  if (!confirm("Удалить подписку? Действие необратимо.")) return;
  await API.delete(`/api/users/${userId}/subs/${subId}`);
  toast("Подписка удалена");
  openUserDetail(userId);
}

function promoRewardLabel(p) {
  if (p.promo_type === "balance") return `${p.balance_amount || 0} ₽ на баланс`;
  return `${p.discount_percent || 0}% / ${p.discount_amount || 0} ₽`;
}

async function loadPromos() {
  const list = await API.get("/api/marketing/promocodes");
  const tbody = document.getElementById("promos-tbody");
  if (!list.length) {
    tbody.innerHTML = '<tr><td colspan="7" class="empty-state">Промокодов нет</td></tr>';
    return;
  }
  tbody.innerHTML = list
    .map((p) => {
      const max = p.max_activations ?? p.max_uses;
      const used = p.activations ?? p.used_count ?? 0;
      const limit = max ? `${used}/${max}` : `${used}/∞`;
      const typeBadge =
        p.promo_type === "balance"
          ? '<span class="badge badge-success">баланс</span>'
          : '<span class="badge badge-violet">скидка</span>';
      return `
    <tr>
      <td><code>${escapeHtml(p.code)}</code></td>
      <td>${typeBadge}</td>
      <td>${promoRewardLabel(p)}</td>
      <td>${limit}</td>
      <td>${p.expires_at ? formatDate(p.expires_at) : "∞"}</td>
      <td>${p.is_active ? '<span class="badge badge-success">вкл</span>' : '<span class="badge badge-muted">выкл</span>'}</td>
      <td><button class="btn btn-ghost btn-sm" data-toggle="${p.id}" data-active="${p.is_active}">${p.is_active ? "Выкл" : "Вкл"}</button></td>
    </tr>`;
    })
    .join("");

  tbody.querySelectorAll("[data-toggle]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await API.patch(`/api/marketing/promocodes/${btn.dataset.toggle}`, {
        is_active: btn.dataset.active !== "true",
      });
      toast("Промокод обновлён");
      loadPromos();
    });
  });
}

async function loadReferralMetrics() {
  const s = await API.get("/api/marketing/referrals/stats");
  document.getElementById("referral-metrics").innerHTML = `
    <div class="metric-card">
      <div class="metric-icon"><i data-lucide="users-round"></i></div>
      <div class="metric-value">${s.users_with_referrer}</div>
      <div class="metric-label">Пользователей с реферером</div>
    </div>
    <div class="metric-card accent-green">
      <div class="metric-icon"><i data-lucide="award"></i></div>
      <div class="metric-value">${(s.top_referrers || []).length}</div>
      <div class="metric-label">В топ-10 рефереров</div>
    </div>`;
  iconsRefresh();
}

async function loadBroadcasts() {
  const list = await API.get("/api/marketing/broadcasts");
  document.getElementById("broadcasts-tbody").innerHTML =
    list.length === 0
      ? '<tr><td colspan="4">Нет рассылок</td></tr>'
      : list
          .map(
            (b) => `
    <tr>
      <td>${b.id}</td>
      <td><span class="badge">${b.status}</span></td>
      <td>${b.sent_count} / ${b.total_users}</td>
      <td>${formatDate(b.created_at)}</td>
    </tr>`
          )
          .join("");
}

async function loadSettings() {
  const bot = await API.get("/api/settings/bot");
  document.getElementById("setting-autobuyer").checked = !!bot.autobuyer;
  document.getElementById("setting-techwork").checked = !!bot.tech_work;
  const prices = await API.get("/api/settings/prices");
  const subs = prices.subscriptions || {};
  document.getElementById("price-mount-1").value = subs.mount_1 ?? 100;
  document.getElementById("price-mount-3").value = subs.mount_3 ?? 200;
  document.getElementById("price-mount-6").value = subs.mount_6 ?? 350;
  document.getElementById("price-mount-12").value = subs.mount_12 ?? 600;
  document.getElementById("price-device").value = prices.device_price ?? 70;
  document.getElementById("price-discount").value = prices.global_discount_percent ?? 0;
}

async function loadProfile() {
  document.getElementById("profile-2fa-status").textContent = currentAdmin.totp_enabled ? "включена" : "выключена";
  const sessions = await API.get("/api/profile/sessions");
  document.getElementById("sessions-tbody").innerHTML = sessions
    .map(
      (s) => `
    <tr>
      <td>${s.is_current ? '<span class="badge badge-success">текущая</span>' : s.id.slice(0, 8) + "…"}</td>
      <td>${escapeHtml(s.ip_address || "—")}</td>
      <td>${formatDate(s.created_at)}</td>
      <td>${s.revoked_at ? "—" : s.is_current ? "" : `<button class="btn btn-danger btn-sm" data-revoke="${s.id}">Отозвать</button>`}</td>
    </tr>`
    )
    .join("");
  document.getElementById("sessions-tbody").querySelectorAll("[data-revoke]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await API.delete(`/api/profile/sessions/${btn.dataset.revoke}`);
      toast("Сессия отозвана");
      loadProfile();
    });
  });
  iconsRefresh();
}

async function loadAudit() {
  const rows = await API.get("/api/settings/audit?limit=40");
  document.getElementById("audit-tbody").innerHTML = rows
    .map(
      (r) => `
    <tr>
      <td>${formatDate(r.created_at)}</td>
      <td>${escapeHtml(r.username || "—")}</td>
      <td><span class="badge">${escapeHtml(r.action)}</span></td>
      <td><code style="font-size:0.7rem">${escapeHtml(JSON.stringify(r.details || {}))}</code></td>
    </tr>`
    )
    .join("");
}

document.addEventListener("DOMContentLoaded", async () => {
  await ensureAuth();
  iconsRefresh();

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.section;
      showSection(id);
      if (id === "section-dashboard") loadDashboard();
      if (id === "section-users") loadUsers();
      if (id === "section-marketing") {
        loadReferralMetrics();
        loadPromos();
        loadBroadcasts();
      }
      if (id === "section-settings") loadSettings();
      if (id === "section-profile") loadProfile();
      if (id === "section-audit") loadAudit();
    });
  });

  document.querySelectorAll("#user-tabs .tab").forEach((tab) => {
    tab.addEventListener("click", async () => {
      const name = tab.dataset.tab;
      switchUserTab(name);
      const userId = document.getElementById("edit-user-id")?.value;
      if (name === "subs" && userId) await loadUserSubs(userId);
      if (name === "profile" && currentUserData?.user) fillUserForm(currentUserData.user);
    });
  });

  document.querySelectorAll(".promo-type-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedPromoType = btn.dataset.type;
      document.querySelectorAll(".promo-type-btn").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".promo-field-balance").forEach((el) => el.classList.toggle("hidden", selectedPromoType !== "balance"));
      document.querySelectorAll(".promo-field-discount").forEach((el) => el.classList.toggle("hidden", selectedPromoType !== "discount"));
    });
  });

  document.getElementById("logout-btn")?.addEventListener("click", async () => {
    await API.post("/api/auth/logout", {});
    window.location.href = "/";
  });

  document.getElementById("users-search")?.addEventListener("input", (e) => {
    clearTimeout(window._searchT);
    window._searchT = setTimeout(() => loadUsers(e.target.value), 300);
  });

  document.getElementById("user-edit-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("edit-user-id").value;
    await API.patch(`/api/users/${id}`, {
      role: document.getElementById("edit-role").value,
      balance: parseInt(document.getElementById("edit-balance").value, 10),
      referral_percent: parseInt(document.getElementById("edit-referral").value, 10),
      full_name: document.getElementById("edit-fullname").value,
      username: document.getElementById("edit-username").value,
      banned: document.getElementById("edit-banned").checked,
    });
    toast("Пользователь сохранён");
    openUserDetail(id);
  });

  document.getElementById("sub-edit-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const subId = document.getElementById("sub-edit-id").value;
    const userId = document.getElementById("sub-edit-user-id").value;
    const expireVal = document.getElementById("sub-edit-expire").value;
    await API.patch(`/api/users/${userId}/subs/${subId}`, {
      device_count: parseInt(document.getElementById("sub-edit-devices").value, 10),
      expire_at: expireVal ? new Date(expireVal).toISOString() : null,
      sub_link: document.getElementById("sub-edit-link").value,
    });
    toast("Подписка обновлена");
    closeSubModal();
    openUserDetail(userId);
  });

  document.getElementById("sub-modal-cancel")?.addEventListener("click", closeSubModal);
  document.getElementById("sub-modal")?.addEventListener("click", (e) => {
    if (e.target.id === "sub-modal") closeSubModal();
  });

  document.getElementById("back-users")?.addEventListener("click", () => {
    showSection("section-users");
    loadUsers();
  });

  document.getElementById("promo-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const expires = fd.get("expires_at");
    await API.post("/api/marketing/promocodes", {
      code: fd.get("code"),
      promo_type: selectedPromoType,
      balance_amount: parseInt(fd.get("balance_amount") || "0", 10),
      discount_percent: parseInt(fd.get("discount_percent") || "0", 10),
      discount_amount: parseInt(fd.get("discount_amount") || "0", 10),
      max_activations: fd.get("max_activations") ? parseInt(fd.get("max_activations"), 10) : null,
      expires_at: expires ? new Date(expires).toISOString() : null,
    });
    e.target.reset();
    toast("Промокод создан");
    loadPromos();
  });

  document.getElementById("broadcast-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!confirm("Запустить рассылку всем пользователям?")) return;
    await API.post("/api/marketing/broadcasts", {
      message_text: document.getElementById("broadcast-text").value,
    });
    toast("Рассылка запущена");
    loadBroadcasts();
  });

  document.getElementById("settings-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    await API.patch("/api/settings/bot", {
      autobuyer: document.getElementById("setting-autobuyer").checked,
      tech_work: document.getElementById("setting-techwork").checked,
    });
    await API.put("/api/settings/prices", {
      subscriptions: {
        mount_1: parseInt(document.getElementById("price-mount-1").value, 10),
        mount_3: parseInt(document.getElementById("price-mount-3").value, 10),
        mount_6: parseInt(document.getElementById("price-mount-6").value, 10),
        mount_12: parseInt(document.getElementById("price-mount-12").value, 10),
      },
      device_price: parseInt(document.getElementById("price-device").value, 10),
      global_discount_percent: parseInt(document.getElementById("price-discount").value, 10) || 0,
    });
    toast("Настройки сохранены");
  });

  document.getElementById("password-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await API.post("/api/profile/password", {
      current_password: fd.get("current"),
      new_password: fd.get("new"),
    });
    e.target.reset();
    toast("Пароль изменён");
  });

  document.getElementById("btn-2fa-setup")?.addEventListener("click", async () => {
    const data = await API.post("/api/profile/2fa/setup", {});
    document.getElementById("totp-secret").textContent = data.secret;
    document.getElementById("totp-uri").href = data.uri;
    document.getElementById("totp-setup").classList.remove("hidden");
    iconsRefresh();
  });

  document.getElementById("btn-2fa-enable")?.addEventListener("click", async () => {
    const code = document.getElementById("totp-enable-code").value;
    await API.post("/api/profile/2fa/enable", { code });
    currentAdmin.totp_enabled = true;
    toast("2FA включена");
    loadProfile();
  });

  document.getElementById("btn-2fa-disable")?.addEventListener("click", async () => {
    const code = prompt("Код 2FA для отключения:");
    if (!code) return;
    await API.post("/api/profile/2fa/disable", { code });
    toast("2FA отключена");
    loadProfile();
  });

  document.getElementById("btn-revoke-all")?.addEventListener("click", async () => {
    if (!confirm("Завершить все сессии кроме текущей?")) return;
    await API.post("/api/profile/sessions/revoke-all", {});
    toast("Сессии завершены");
    loadProfile();
  });

  showSection("section-dashboard");
  loadDashboard();
});
