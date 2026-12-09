document.addEventListener("DOMContentLoaded", () => {
  requestAnimationFrame(() => document.body.classList.add("loaded"));

  // Web Audio Micro-SFX Engine (Zero external audio files)
  let soundEnabled = localStorage.getItem("cbx_sound") !== "off";
  const audioCtx = () => new (window.AudioContext || window.webkitAudioContext)();
  function playTone(freq = 520, dur = 0.055, type = "sine", vol = 0.035) {
    if (!soundEnabled) return;
    try {
      const ctx = audioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.35, ctx.currentTime + dur);
      gain.gain.setValueAtTime(vol, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + dur);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + dur);
    } catch (_) {}
  }

  // Sound Toggle Button in Navbar
  const navLinks = document.querySelector(".nav-links");
  if (navLinks) {
    const cmdBtn = document.createElement("button");
    cmdBtn.type = "button";
    cmdBtn.className = "btn btn-secondary";
    cmdBtn.style.padding = "0.42rem 0.78rem";
    cmdBtn.style.fontSize = "0.82rem";
    cmdBtn.innerHTML = 'Quick Search <span class="kbd-tag">Ctrl+K</span>';
    cmdBtn.addEventListener("click", () => openCmd());
    navLinks.prepend(cmdBtn);

    const sndBtn = document.createElement("button");
    sndBtn.type = "button";
    sndBtn.className = "btn btn-secondary";
    sndBtn.style.padding = "0.42rem 0.68rem";
    sndBtn.title = "Toggle UI Sound FX";
    sndBtn.textContent = soundEnabled ? "SFX: ON" : "SFX: OFF";
    sndBtn.addEventListener("click", () => {
      soundEnabled = !soundEnabled;
      localStorage.setItem("cbx_sound", soundEnabled ? "on" : "off");
      sndBtn.textContent = soundEnabled ? "SFX: ON" : "SFX: OFF";
      if (soundEnabled) playTone(660, 0.08);
      showToast(soundEnabled ? "Interactive UI Sound FX Enabled" : "Sound FX Muted");
    });
    navLinks.appendChild(sndBtn);
  }

  // Toast Notification Helper
  const toastStack = document.createElement("div");
  toastStack.className = "toast-stack";
  document.body.appendChild(toastStack);
  window.showToast = (msg) => {
    const t = document.createElement("div");
    t.className = "toast-msg";
    t.textContent = msg;
    toastStack.appendChild(t);
    setTimeout(() => {
      t.style.opacity = "0";
      t.style.transform = "translateY(10px)";
      t.style.transition = "all 0.3s ease";
      setTimeout(() => t.remove(), 320);
    }, 3200);
  };

  // Confetti Celebration Burst
  window.launchConfetti = () => {
    const colors = ["#38bdf8", "#818cf8", "#34d399", "#fbbf24", "#f472b6"];
    for (let i = 0; i < 65; i++) {
      const p = document.createElement("div");
      p.style.position = "fixed";
      p.style.left = `${50 + (Math.random() - 0.5) * 30}%`;
      p.style.top = "42%";
      p.style.width = `${6 + Math.random() * 6}px`;
      p.style.height = `${6 + Math.random() * 6}px`;
      p.style.background = colors[i % colors.length];
      p.style.borderRadius = Math.random() > 0.5 ? "50%" : "2px";
      p.style.zIndex = "9999";
      p.style.pointerEvents = "none";
      document.body.appendChild(p);
      const dx = (Math.random() - 0.5) * 620;
      const dy = (Math.random() - 0.75) * 520;
      p.animate([
        { transform: "translate(0,0) rotate(0deg)", opacity: 1 },
        { transform: `translate(${dx}px, ${dy + 260}px) rotate(${Math.random() * 720}deg)`, opacity: 0 }
      ], { duration: 1300 + Math.random() * 600, easing: "cubic-bezier(0.16, 1, 0.3, 1)" })
       .onfinish = () => p.remove();
    }
  };

  // Trigger confetti automatically if success alert exists on page
  if (document.querySelector(".alert-success")) {
    launchConfetti();
    playTone(587, 0.09);
    setTimeout(() => playTone(880, 0.14), 90);
  }

  // Top Scroll Laser & Ambient Cursor Glow
  const laser = document.createElement("div");
  laser.className = "scroll-laser";
  document.body.appendChild(laser);

  const glow = document.createElement("div");
  glow.className = "cursor-glow";
  document.body.appendChild(glow);
  window.addEventListener("mousemove", (e) => {
    glow.style.left = `${e.clientX}px`;
    glow.style.top = `${e.clientY}px`;
  }, { passive: true });

  const nav = document.querySelector(".navbar");
  window.addEventListener("scroll", () => {
    const h = document.documentElement;
    const pct = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) * 100;
    laser.style.width = `${pct}%`;
    if (nav) nav.classList.toggle("scrolled", window.scrollY > 18);
  }, { passive: true });

  // Smooth Page Exit
  document.querySelectorAll("a[href]").forEach((link) => {
    const href = link.getAttribute("href");
    if (!href || href.startsWith("#") || href.startsWith("javascript:") || link.target === "_blank") return;
    link.addEventListener("click", (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      playTone(460, 0.05);
      document.body.classList.add("leaving");
      setTimeout(() => { window.location.href = href; }, 210);
    });
  });

  // Staggered Scroll Reveal
  const reveals = document.querySelectorAll(".reveal");
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.06 });
  reveals.forEach((el, idx) => {
    el.style.transitionDelay = `${Math.min(idx * 50, 400)}ms`;
    io.observe(el);
  });

  // 3D Magnetic Tilt & Spotlight Glow on Book Cards
  document.querySelectorAll(".book-card").forEach((card) => {
    card.addEventListener("mousemove", (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      card.style.setProperty("--mx", `${x}px`);
      card.style.setProperty("--my", `${y}px`);
      const rotateY = ((x / rect.width) - 0.5) * 11;
      const rotateX = ((y / rect.height) - 0.5) * -11;
      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-7px)`;
    });
    card.addEventListener("mouseleave", () => {
      card.style.transform = "perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0)";
    });
  });

  // Button Ripple & Tactile Click Sound
  document.querySelectorAll(".btn").forEach((btn) => {
    btn.addEventListener("click", function (e) {
      playTone(540, 0.05);
      const circle = document.createElement("span");
      const diameter = Math.max(this.clientWidth, this.clientHeight);
      const radius = diameter / 2;
      const rect = this.getBoundingClientRect();
      circle.style.width = circle.style.height = `${diameter}px`;
      circle.style.left = `${e.clientX - rect.left - radius}px`;
      circle.style.top = `${e.clientY - rect.top - radius}px`;
      circle.classList.add("ripple-circle");
      const old = this.querySelector(".ripple-circle");
      if (old) old.remove();
      this.appendChild(circle);
    });
  });

  // Animated Counters
  document.querySelectorAll("[data-count]").forEach((el) => {
    const target = parseInt(el.getAttribute("data-count"), 10) || 0;
    const duration = 950;
    const start = performance.now();
    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 4);
      el.textContent = Math.round(eased * target);
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });

  // Instant Live Client-Side Filter on Index Page
  const qInput = document.getElementById("q");
  const codeInput = document.getElementById("course_code");
  const bookCards = Array.from(document.querySelectorAll(".books-grid .book-card"));
  if (qInput && bookCards.length) {
    const liveFilter = () => {
      const qVal = qInput.value.trim().toLowerCase();
      const cVal = (codeInput ? codeInput.value : "").trim().toLowerCase();
      bookCards.forEach((card) => {
        const txt = card.textContent.toLowerCase();
        const match = (!qVal || txt.includes(qVal)) && (!cVal || txt.includes(cVal));
        card.style.display = match ? "flex" : "none";
      });
    };
    qInput.addEventListener("input", liveFilter);
    if (codeInput) codeInput.addEventListener("input", liveFilter);
  }

  // Live 3D Book Preview on Sell a Book Page
  const prevTitle = document.getElementById("preview-title");
  if (prevTitle) {
    const bind = (inputId, targetId, fallback, prefix = "", suffix = "") => {
      const inp = document.getElementById(inputId);
      const out = document.getElementById(targetId);
      if (!inp || !out) return;
      inp.addEventListener("input", () => {
        const v = inp.value.trim();
        out.textContent = v ? `${prefix}${v}${suffix}` : fallback;
      });
    };
    bind("title", "preview-title", "Your Textbook Title Appears Here");
    bind("course_code", "preview-code", "CS101");
    bind("condition", "preview-cond", "Like New");
    bind("price", "preview-price", "250 EGP", "", " EGP");
    const imgInp = document.getElementById("image_url");
    const imgOut = document.getElementById("preview-img");
    const imgPh = document.getElementById("preview-ph");
    if (imgInp && imgOut && imgPh) {
      imgInp.addEventListener("input", () => {
        const url = imgInp.value.trim();
        if (url) {
          imgOut.src = url;
          imgOut.style.display = "block";
          imgPh.style.display = "none";
        } else {
          imgOut.style.display = "none";
          imgPh.style.display = "block";
        }
      });
    }
  }

  // Interactive Campus Hub Cards Sync with Select
  const hubCards = document.querySelectorAll(".hub-card");
  const mpSelect = document.getElementById("meeting_point");
  if (hubCards.length && mpSelect) {
    hubCards.forEach((hc) => {
      hc.addEventListener("click", () => {
        const val = hc.getAttribute("data-point");
        mpSelect.value = val;
        hubCards.forEach((c) => c.classList.toggle("selected", c === hc));
        playTone(620, 0.06);
        showToast(`Selected pickup hub: ${val}`);
      });
    });
  }

  // Global Command Palette (Ctrl + K)
  const backdrop = document.createElement("div");
  backdrop.className = "cmd-backdrop";
  backdrop.innerHTML = `
    <div class="cmd-modal" role="dialog" aria-label="Quick Command Search">
      <div class="cmd-header">
        <span style="font-size:0.85rem; font-weight:800; color:#38bdf8;">SEARCH</span>
        <input type="text" id="cmd-input" placeholder="Search textbooks, courses, or jump to a page...">
        <span class="kbd-tag">ESC</span>
      </div>
      <div class="cmd-list" id="cmd-list"></div>
    </div>
  `;
  document.body.appendChild(backdrop);

  const staticCommands = [
    { label: "Browse All Textbooks", sub: "Home Marketplace", href: "/" },
    { label: "Sell a Used Textbook", sub: "Create New Listing", href: "/books/new" },
    { label: "My Reservations Dashboard", sub: "Track Incoming Buyers", href: "/my-reserved-books" },
    { label: "Filter: Python Textbooks", sub: "Quick Search", href: "/?q=Python" },
    { label: "Filter: Under 250 EGP", sub: "Budget Friendly", href: "/?max_price=250" },
    { label: "Student Login", sub: "Account Access", href: "/login" },
  ];

  // Also index books currently visible on page
  document.querySelectorAll(".book-card").forEach((c) => {
    const a = c.querySelector(".book-title a");
    const tag = c.querySelector(".course-tag");
    const price = c.querySelector(".book-price");
    if (a) {
      staticCommands.unshift({
        label: `${a.textContent.trim()}`,
        sub: `${tag ? tag.textContent.trim() : ""} ? ${price ? price.textContent.trim() : ""}`,
        href: a.getAttribute("href"),
      });
    }
  });

  const cmdInput = document.getElementById("cmd-input");
  const cmdList = document.getElementById("cmd-list");

  function renderCmd(filter = "") {
    const q = filter.trim().toLowerCase();
    const items = staticCommands.filter(
      (it) => !q || it.label.toLowerCase().includes(q) || it.sub.toLowerCase().includes(q)
    );
    cmdList.innerHTML = items.length
      ? items.map((it) => `
          <a href="${it.href}" class="cmd-item">
            <span><strong>${it.label}</strong></span>
            <span class="kbd-tag">${it.sub}</span>
          </a>`).join("")
      : `<div style="padding:1rem; text-align:center; color:#94a3b8;">No matching commands or books</div>`;
  }

  window.openCmd = () => {
    backdrop.classList.add("open");
    playTone(580, 0.06);
    renderCmd("");
    setTimeout(() => cmdInput.focus(), 30);
  };

  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) backdrop.classList.remove("open");
  });
  cmdInput.addEventListener("input", () => renderCmd(cmdInput.value));

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      backdrop.classList.contains("open") ? backdrop.classList.remove("open") : openCmd();
    } else if (e.key === "Escape") {
      backdrop.classList.remove("open");
    }
  });
});
