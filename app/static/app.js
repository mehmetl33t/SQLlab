(() => {
  const VIEWS = ["home", "about", "login", "dashboard", "receipts", "campaigns"];
  let currentUser = null;

  function createEl(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function navigateTo(viewName) {
    const target = VIEWS.includes(viewName) ? viewName : "home";
    VIEWS.forEach((v) => {
      const sec = document.getElementById(`view-${v}`);
      if (sec) sec.hidden = v !== target;
    });

    document.querySelectorAll(".nav-link").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.nav === target);
    });

    if (window.location.hash !== `#${target}`) {
      history.replaceState(null, "", `#${target}`);
    }
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  document.querySelectorAll("[data-nav]").forEach((el) => {
    el.addEventListener("click", (ev) => {
      ev.preventDefault();
      navigateTo(el.dataset.nav);
    });
  });

  // Vadeli Mevduat Hesaplayıcı
  function updateDepositCalc() {
    const principal = parseFloat(document.getElementById("calcAmount").value) || 0;
    const days = parseFloat(document.getElementById("calcDays").value) || 0;
    const gross = principal * 0.475 * (days / 365);
    const net = gross * 0.925;
    const fmt = new Intl.NumberFormat("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    document.getElementById("calcNetProfit").textContent = `${fmt.format(net)} ₺`;
    document.getElementById("calcTotalVal").textContent = `${fmt.format(principal + net)} ₺`;
  }

  document.getElementById("calcAmount").addEventListener("input", updateDepositCalc);
  document.getElementById("calcDays").addEventListener("input", updateDepositCalc);
  updateDepositCalc();

  function renderSessionUI() {
    const guestEl = document.getElementById("guestActions");
    const userEl = document.getElementById("userActions");
    if (!currentUser) {
      guestEl.hidden = false;
      userEl.hidden = true;
      return;
    }

    guestEl.hidden = true;
    userEl.hidden = false;
    document.getElementById("headerUserBtn").textContent = `${currentUser.full_name} · Hesabım`;

    document.getElementById("dashBranch").textContent = currentUser.branch_name || "";
    document.getElementById("dashWelcomeName").textContent = `Hoş geldiniz, ${currentUser.full_name}`;
    document.getElementById("dashRoleTitle").textContent = `${currentUser.role_title} (${currentUser.email})`;
    document.getElementById("dashIban").textContent = currentUser.iban || "";
    document.getElementById("dashAccountNo").textContent = currentUser.account_no || "-";
    document.getElementById("dashBalance").textContent = currentUser.balance_try || "0,00 ₺";
  }

  async function checkSession() {
    const resp = await fetch("/api/v1/auth/session");
    const data = await resp.json();
    if (data.authenticated && data.user) {
      currentUser = data.user;
      renderSessionUI();
    }
  }

  // SENARYO 1: GİRİŞ FORMU
  document.getElementById("loginForm").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const feedback = document.getElementById("loginFeedback");
    feedback.hidden = true;

    const email = document.getElementById("loginEmail").value;
    const password = document.getElementById("loginPassword").value;

    const resp = await fetch("/api/v1/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await resp.json();

    if (data.authenticated && data.user) {
      currentUser = data.user;
      renderSessionUI();
      navigateTo("dashboard");
      return;
    }

    feedback.hidden = false;
    feedback.className = "alert-box is-error";
    feedback.textContent = data.message || "Giriş başarısız.";
  });

  document.getElementById("logoutBtn").addEventListener("click", async () => {
    await fetch("/api/v1/auth/logout", { method: "POST" });
    currentUser = null;
    renderSessionUI();
    navigateTo("home");
  });

  // SENARYO 2: E-DEKONT SORGULAMA
  document.getElementById("receiptVerifyForm").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const receiptNo = document.getElementById("receiptInput").value;
    const errBox = document.getElementById("receiptErrorBox");
    const tableWrap = document.getElementById("receiptTableWrap");
    const tbody = document.getElementById("receiptTbody");

    errBox.hidden = true;
    tableWrap.hidden = true;
    tbody.replaceChildren();

    const qs = new URLSearchParams({ receipt_no: receiptNo });
    const resp = await fetch(`/api/v1/receipts/verify?${qs.toString()}`);
    const data = await resp.json();

    if (data.status !== "ok") {
      errBox.hidden = false;
      errBox.textContent = data.message || "Sorgu sırasında hata oluştu.";
      return;
    }

    tableWrap.hidden = false;
    if (!data.items || data.items.length === 0) {
      const tr = createEl("tr");
      const td = createEl("td", null, "Girilen referans numarasına ait dekont kaydı bulunamadı.");
      td.colSpan = 4;
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    data.items.forEach((item) => {
      const tr = createEl("tr");
      tr.append(
        createEl("td", null, item.receipt_no),
        createEl("td", null, item.sender_name),
        createEl("td", null, item.amount_text),
        createEl("td", null, item.description)
      );
      tbody.appendChild(tr);
    });
  });

  // SENARYO 3: KAMPANYA ARAMA
  async function loadCampaigns(q = "") {
    const errEl = document.getElementById("campaignError");
    const tbody = document.getElementById("campaignsTbody");
    errEl.hidden = true;
    tbody.replaceChildren();

    const qs = new URLSearchParams({ q });
    const resp = await fetch(`/api/v1/campaigns?${qs.toString()}`);
    const data = await resp.json();

    if (data.status !== "ok") {
      errEl.hidden = false;
      errEl.textContent = data.message || "Arama tamamlanamadı.";
      return;
    }

    if (!data.items || data.items.length === 0) {
      const tr = createEl("tr");
      const td = createEl("td", null, "Eşleşen kampanya veya şube bulunamadı.");
      td.colSpan = 4;
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    data.items.forEach((item) => {
      const tr = createEl("tr");
      tr.append(
        createEl("td", null, item.ref_code),
        createEl("td", null, item.title),
        createEl("td", null, item.category),
        createEl("td", null, item.summary)
      );
      tbody.appendChild(tr);
    });
  }

  document.getElementById("campaignSearchForm").addEventListener("submit", (ev) => {
    ev.preventDefault();
    loadCampaigns(document.getElementById("campaignQuery").value);
  });

  document.querySelectorAll(".pill-btn").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".pill-btn").forEach((p) => p.classList.toggle("is-active", p === pill));
      const q = pill.dataset.q || "";
      document.getElementById("campaignQuery").value = q;
      loadCampaigns(q);
    });
  });

  // =========================================================================
  // SAĞ ALT AÇILIR-KAPANIR GÖREV & İPUCU REHBERİ (%100 GERÇEK HAYAT AKIŞI)
  // =========================================================================
  const GUIDE_STAGES = [
    {
      id: 1,
      label: "Görev 1: Hedef Keşfi ve Yönetici Girişi (Login Bypass)",
      placeholder: "8 haneli Müşteri Hesap Numarasını girin",
      question:
        "SiberBank web sitesini gezerek önce banka Genel Müdürünün kurumsal e-posta adresini bulun. Ardından İnternet Şubesi giriş kutusundaki e-posta format kontrolünü F12 İncele ile kaldırıp, genel müdürün hesabına şifresini bilmeden giriş yapın. Panelde görünen 8 haneli 'Müşteri Hesap Numarası' nedir?",
      hints: [
        "1. Adım (E-Posta Bulma): Üst menüdeki 'Hakkımızda' sayfasına bakarak SiberBank Genel Müdürünün kurumsal e-posta adresini öğrenin.",
        "2. Adım (F12 ile Kısıtı Kaldırma): İnternet Şubesi ekranında e-posta kutusuna sağ tıklayıp 'İncele (F12 -> Elements)' deyin. Tarayıcı tek tırnak (') yazmanıza izin vermesin diye konulan type=\"email\" özniteliğine çift tıklayıp type=\"text\" yapın.",
        "3. Adım (Şifreyi İptal Etme): E-posta kutusuna genel müdürün e-postasının hemen sonuna tek tırnak ve iki tire ekleyerek yazın (kerem.soylu@siberbank.com.tr' --), parolaya rastgele bir şey (123) girip Giriş Yap deyin.",
      ],
    },
    {
      id: 2,
      label: "Görev 2: Özel Dekontları Sızdırma (Filtre Atlatma)",
      placeholder: "Gizli SWIFT referans kodunu (SWF-...) girin",
      question:
        "E-Dekont Sorgulama ekranında normalde her müşteri yalnızca referans kodunu bildiği tek dekontu görebilmektedir. Sorgu filtresini atlatarak tüm banka müşterilerinin transferlerini ekrana dökün. Genel Müdürün yurt dışına yaptığı gizli SWIFT transferinin referans kodu nedir?",
      hints: [
        "Önce örnek kod olan DCK-2026-104 değerini sorgulayın; arka planda WHERE receipt_no = 'DCK-2026-104' sorgusu çalışır.",
        "Tek tırnağı kapatıp her zaman doğru olan bir mantıksal koşul eklerseniz tablodaki tüm müşterilerin dekontları aynı anda listelenir.",
        "Dekont kutusuna ' OR 1=1 -- yazıp Dekontu Görüntüle düğmesine basın.",
      ],
    },
    {
      id: 3,
      label: "Görev 3: Yönetici Maaş Bordrosunu Çekme (UNION SELECT)",
      placeholder: "Kerem Soylu'nun maaş tutarını (Örn: 850000) girin",
      question:
        "Kampanyalar & Şubeler sayfasının HTML kaynak kodunda (F12 -> Elements) yazılımcının unuttuğu nottan personel maaş tablosunun adını ve sütunlarını bulun. Ardından arama kutusunda UNION SELECT kullanarak Genel Müdür Kerem Soylu'nun aylık maaşını ekrana getirin.",
      hints: [
        "Kampanyalar sayfasındayken sağ tıklayıp 'İncele (F12 -> Elements)' açın ve <section id=\"view-campaigns\"> satırının hemen altındaki yeşil yorum satırını (<!-- TODO ... -->) okuyun.",
        "Yorum satırında tablo adının 'personel' ve 4 sütununun 'id, isim, gorev, maas' olduğunu göreceksiniz. Kampanya tablosu da 4 sütunlu olduğu için doğrudan UNION SELECT ile birleştirilebilir!",
        "Arama kutusuna şunu yazıp Ara düğmesine basın: ' UNION SELECT id, isim, gorev, maas FROM personel --",
      ],
    },
  ];

  let activeGuideStage = 1;
  let solvedStages = [];

  const guideToggleBtn = document.getElementById("guideToggleBtn");
  const guideCloseBtn = document.getElementById("guideCloseBtn");
  const guideDrawer = document.getElementById("guideDrawer");
  const guideStageTabs = document.getElementById("guideStageTabs");
  const guideStageLabel = document.getElementById("guideStageLabel");
  const guideQuestionText = document.getElementById("guideQuestionText");
  const guideHintsWrap = document.getElementById("guideHintsWrap");
  const guideProgressBadge = document.getElementById("guideProgressBadge");
  const guideSolvedSub = document.getElementById("guideSolvedSub");
  const guideFlagForm = document.getElementById("guideFlagForm");
  const guideFlagInput = document.getElementById("guideFlagInput");
  const guideFlagFeedback = document.getElementById("guideFlagFeedback");

  function setDrawerOpen(open) {
    guideDrawer.hidden = !open;
    guideToggleBtn.setAttribute("aria-expanded", String(open));
    guideToggleBtn.hidden = open;
  }

  guideToggleBtn.addEventListener("click", () => setDrawerOpen(true));
  guideCloseBtn.addEventListener("click", () => setDrawerOpen(false));

  function renderGuide() {
    guideProgressBadge.textContent = `${solvedStages.length}/3`;
    guideSolvedSub.textContent = `${solvedStages.length} / 3 görev tamamlandı`;

    guideStageTabs.replaceChildren();
    GUIDE_STAGES.forEach((st) => {
      const done = solvedStages.includes(st.id);
      const btn = createEl("button", "guide-tab-btn", done ? `Görev ${st.id} ✓` : `Görev ${st.id}`);
      btn.type = "button";
      btn.setAttribute("role", "tab");
      btn.setAttribute("aria-selected", String(st.id === activeGuideStage));
      btn.classList.toggle("is-active", st.id === activeGuideStage);
      btn.classList.toggle("is-done", done);
      btn.addEventListener("click", () => {
        activeGuideStage = st.id;
        guideFlagFeedback.hidden = true;
        renderGuide();
      });
      guideStageTabs.appendChild(btn);
    });

    const current = GUIDE_STAGES.find((s) => s.id === activeGuideStage) || GUIDE_STAGES[0];
    guideStageLabel.textContent = current.label;
    guideQuestionText.textContent = current.question;
    guideFlagInput.placeholder = current.placeholder;

    guideHintsWrap.replaceChildren();
    current.hints.forEach((hintText, idx) => {
      const details = createEl("details", "hint-item");
      const summary = createEl("summary", null, `İpucu ${idx + 1}'i Göster`);
      const body = createEl("p", null, hintText);
      details.append(summary, body);
      guideHintsWrap.appendChild(details);
    });
  }

  async function loadChallengeProgress() {
    const resp = await fetch("/api/v1/challenge/progress");
    const data = await resp.json();
    solvedStages = data.solved_stages || [];
    renderGuide();
  }

  guideFlagForm.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const answer = guideFlagInput.value.trim();
    if (!answer) return;

    const resp = await fetch("/api/v1/challenge/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answer }),
    });
    const data = await resp.json();

    guideFlagFeedback.hidden = false;
    guideFlagFeedback.className = `guide-flag-msg ${data.valid ? "is-ok" : "is-err"}`;
    guideFlagFeedback.textContent = data.message;

    if (data.valid) {
      guideFlagInput.value = "";
      solvedStages = data.solved_stages || [];
      if (data.stage < 3) {
        activeGuideStage = data.stage + 1;
      }
      renderGuide();
    }
  });

  const initialHash = window.location.hash.replace("#", "");
  if (VIEWS.includes(initialHash)) {
    navigateTo(initialHash);
  }
  checkSession();
  loadCampaigns("");
  loadChallengeProgress();
})();
