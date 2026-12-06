/* Portfolio interactions: no remote requests and no persistent form data. */
(() => {
  "use strict";

  const content = window.PORTFOLIO_CONTENT;
  const languages = ["ru", "kk", "en"];
  const storageKeys = { language: "portfolio-language", theme: "portfolio-theme" };
  const filters = ["all", "web", "design", "engineering"];
  const fieldNames = ["name", "email", "message"];
  if (!content || !content.ui || !languages.every((code) => content.ui[code])) return;

  const byId = (id) => document.getElementById(id);
  const state = {
    language: "ru",
    theme: "light",
    filter: "all",
    menuOpen: false,
    errors: {},
    draft: null,
    draftText: "",
    statusKey: ""
  };

  function readPreference(key, allowed, fallback) {
    try {
      const value = window.localStorage.getItem(key);
      return allowed.includes(value) ? value : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function savePreference(key, value) {
    try { window.localStorage.setItem(key, value); } catch (_) { /* Optional storage. */ }
  }

  function t(key) {
    return content.ui[state.language][key] || content.ui.ru[key] || "";
  }

  function localized(value) {
    if (value === null || value === undefined) return "";
    if (typeof value === "object" && !Array.isArray(value)) return localized(value[state.language]);
    return typeof value === "string" || typeof value === "number" ? String(value).trim() : "";
  }

  function node(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = String(text);
    return element;
  }

  function safeHttps(value) {
    if (typeof value !== "string" || /[\u0000-\u0020\u007f]/u.test(value)) return null;
    try {
      const url = new URL(value);
      return url.protocol === "https:" && !url.username && !url.password ? url.href : null;
    } catch (_) {
      return null;
    }
  }

  function validEmail(value) {
    if (typeof value !== "string" || value.length > 254 || /[\s\u0000-\u001f\u007f]/u.test(value)) return false;
    const parts = value.split("@");
    if (parts.length !== 2 || parts[0].length > 64 || !parts[0] || parts[0].startsWith(".") || parts[0].endsWith(".") || parts[0].includes("..")) return false;
    if (!/^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+$/u.test(parts[0])) return false;
    const labels = parts[1].split(".");
    return labels.length > 1 && labels.every((label) => label.length <= 63 && /^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?$/u.test(label)) && /^[A-Za-z]{2,63}$/u.test(labels[labels.length - 1]);
  }

  function approvedEmail() {
    const profile = content.profile || {};
    const email = typeof profile.email === "string" ? profile.email.trim() : "";
    return profile.ownerConfirmed === true && validEmail(email) ? email : null;
  }

  function externalLink(label, destination) {
    const href = safeHttps(destination);
    if (!href) return null;
    const link = node("a", "text-link", label);
    link.href = href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.setAttribute("aria-label", `${label}. ${t("externalLink")}`);
    return link;
  }

  function renderInterface() {
    document.querySelectorAll("[data-i18n]").forEach((element) => {
      element.textContent = t(element.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach((element) => {
      element.setAttribute("aria-label", t(element.dataset.i18nAria));
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
      element.placeholder = t(element.dataset.i18nPlaceholder);
    });
    document.documentElement.lang = state.language;
    document.title = t("metaTitle");
    document.querySelector('meta[name="description"]').content = t("metaDescription");
    document.querySelectorAll("[data-lang]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.lang === state.language));
    });
    updateTheme();
    updateMenu();
  }

  function renderProfile() {
    const profile = content.profile || {};
    const confirmed = profile.ownerConfirmed === true;
    const name = confirmed ? localized(profile.displayName) : "";
    if (name) {
      byId("brand-name").textContent = name;
      byId("hero-identity").textContent = name;
    }
    document.querySelectorAll("[data-profile]").forEach((element) => {
      const value = confirmed ? localized(profile[element.dataset.profile]) : "";
      element.textContent = value || t("notProvided");
      element.classList.toggle("is-pending", !value);
    });
    byId("education-note").hidden = confirmed && ["university", "major", "year", "school"].every((key) => localized(profile[key]));
    document.querySelectorAll("[data-profile-list]").forEach((container) => {
      const raw = confirmed ? profile[container.dataset.profileList] : null;
      const values = Array.isArray(raw) ? raw : raw && Array.isArray(raw[state.language]) ? raw[state.language] : [];
      const entries = values.map(localized).filter(Boolean);
      if (!entries.length) {
        container.replaceChildren(node("p", "muted", t("notProvided")));
        return;
      }
      const list = node("ul", "profile-list");
      entries.forEach((entry) => list.append(node("li", "", entry)));
      container.replaceChildren(list);
    });
    renderContact();
  }

  function renderContact() {
    const email = approvedEmail();
    const container = byId("public-contact");
    if (email) {
      const link = node("a", "text-link public-email", email);
      link.href = `mailto:${encodeURIComponent(email)}`;
      link.setAttribute("aria-label", `${t("emailLinkLabel")}: ${email}`);
      container.replaceChildren(link);
    } else {
      container.replaceChildren(node("p", "contact-availability", t("contactUnavailable")));
    }
    const socials = byId("social-links");
    socials.replaceChildren();
    const profile = content.profile || {};
    if (profile.ownerConfirmed !== true || !Array.isArray(profile.socials)) return;
    const list = node("div", "social-list");
    list.setAttribute("aria-label", t("socialLinksLabel"));
    profile.socials.forEach((social) => {
      const label = localized(social.label || social.title || social.name);
      const link = label ? externalLink(label, social.url || social.href) : null;
      if (link) list.append(link);
    });
    if (list.childElementCount) socials.append(list);
  }

  function renderLearning() {
    const cards = (Array.isArray(content.learning) ? content.learning : []).map((item, index) => {
      const card = node("article", "learning-card");
      const number = node("span", "card-number", String(index + 1).padStart(2, "0"));
      number.setAttribute("aria-hidden", "true");
      card.append(number, node("h3", "", localized(item.title)), node("p", "", localized(item.description)), node("span", "artifact-label", t("learningArtifactLabel")));
      return card;
    });
    byId("learning-grid").replaceChildren(...cards);
  }

  function projectIllustration() {
    const visual = node("div", "project-visual");
    visual.setAttribute("aria-hidden", "true");
    const browser = node("div", "mini-browser");
    const toolbar = node("div", "mini-toolbar");
    for (let i = 0; i < 3; i += 1) toolbar.append(node("i"));
    const page = node("div", "mini-page");
    const copy = node("div", "mini-copy");
    for (let i = 0; i < 5; i += 1) copy.append(node("i"));
    page.append(copy, node("div", "mini-shape"));
    browser.append(toolbar, page);
    visual.append(browser);
    return visual;
  }

  function projectCard(project) {
    const card = node("article", "project-card");
    const body = node("div", "project-body");
    const top = node("div", "project-topline");
    const status = node("span", "status-label", t(project.status === "ready" ? "statusReady" : "statusInProgress"));
    status.setAttribute("aria-label", `${t("projectStatus")}: ${status.textContent}`);
    top.append(status);
    if (Number.isInteger(project.year)) top.append(node("span", "", project.year));
    body.append(top, node("h3", "", localized(project.title)), node("p", "", localized(project.summary)));
    if (Array.isArray(project.tags) && project.tags.length) {
      const tags = node("ul", "project-tags");
      tags.setAttribute("aria-label", t("projectTechnology"));
      project.tags.forEach((tag) => tags.append(node("li", "", tag)));
      body.append(tags);
    }
    const description = localized(project.description);
    if (description) {
      const details = node("details", "project-details");
      details.append(node("summary", "", t("projectDetails")), node("p", "", description));
      body.append(details);
    }
    const links = node("div", "project-links");
    const projectLink = externalLink(t("projectDetails"), project.href);
    const sourceLink = externalLink(t("viewSource"), project.sourceUrl);
    if (projectLink) links.append(projectLink);
    if (sourceLink) links.append(sourceLink);
    if (links.childElementCount) body.append(links);
    card.append(projectIllustration(), body);
    return card;
  }

  function renderProjects() {
    const projects = (Array.isArray(content.projects) ? content.projects : []).filter((project) => {
      const categories = Array.isArray(project.categories) && project.categories.length ? project.categories : [project.category];
      return state.filter === "all" || categories.includes(state.filter);
    });
    byId("projects-grid").replaceChildren(...projects.map(projectCard));
    byId("projects-empty").hidden = projects.length !== 0;
    byId("project-count").textContent = `${t("projectsTitle")}: ${projects.length}`;
    document.querySelectorAll("[data-filter]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.filter === state.filter));
    });
  }

  function updateTheme() {
    document.documentElement.dataset.theme = state.theme;
    const label = t(state.theme === "dark" ? "themeToLight" : "themeToDark");
    byId("theme-toggle").setAttribute("aria-label", label);
    byId("theme-toggle").setAttribute("aria-pressed", String(state.theme === "dark"));
    byId("theme-toggle").title = label;
    document.querySelector('meta[name="theme-color"]').content = state.theme === "dark" ? "#171c24" : "#f4f1e9";
  }

  function updateMenu() {
    byId("site-navigation").classList.toggle("is-open", state.menuOpen);
    byId("menu-toggle").setAttribute("aria-expanded", String(state.menuOpen));
    byId("menu-toggle").setAttribute("aria-label", t(state.menuOpen ? "menuClose" : "menuOpen"));
  }

  function closeMenu(returnFocus = false) {
    state.menuOpen = false;
    updateMenu();
    if (returnFocus) byId("menu-toggle").focus();
  }

  function followMobileSection(link) {
    const target = byId(link.hash.slice(1));
    if (!target) return;
    const focusTarget = target.querySelector("h1, h2") || target;
    focusTarget.setAttribute("tabindex", "-1");
    if (window.location.hash !== link.hash) window.history.pushState(null, "", link.hash);
    target.scrollIntoView({ block: "start" });
    focusTarget.focus({ preventScroll: true });
  }

  function hashTarget() {
    try { return byId(decodeURIComponent(window.location.hash.slice(1))); } catch (_) { return null; }
  }

  function changeLanguage(language, options = {}) {
    if (!languages.includes(language)) return;
    const anchor = hashTarget();
    const oldTop = anchor ? anchor.getBoundingClientRect().top : null;
    const oldScroll = { x: window.scrollX, y: window.scrollY };
    state.language = language;
    renderInterface();
    renderProfile();
    renderLearning();
    renderProjects();
    renderErrors();
    if (state.draft) {
      renderDraft();
      state.statusKey = "draftReady";
    }
    renderFormStatus();
    if (options.persist !== false) savePreference(storageKeys.language, language);
    if (options.updateUrl) {
      try {
        const url = new URL(window.location.href);
        url.searchParams.set("lang", language);
        window.history.replaceState(null, "", url);
      } catch (_) { /* URL synchronization is optional in local-file previews. */ }
    }
    if (options.announce) byId("interface-status").textContent = t("languageChanged");
    if (options.preservePosition) {
      window.requestAnimationFrame(() => {
        const offset = anchor && oldTop !== null ? anchor.getBoundingClientRect().top - oldTop : 0;
        window.scrollTo({ left: oldScroll.x, top: oldScroll.y + offset, behavior: "instant" });
      });
    }
  }

  function fieldError(name, value) {
    const length = Array.from(value).length;
    if (name === "name") return !value ? "requiredName" : length > 80 ? "nameTooLong" : "";
    if (name === "email") return !value ? "requiredEmail" : !validEmail(value) ? "invalidEmail" : "";
    return !value ? "requiredMessage" : length < 10 ? "messageTooShort" : length > 2000 ? "messageTooLong" : "";
  }

  function renderErrors() {
    fieldNames.forEach((name) => {
      const key = state.errors[name];
      const error = byId(`${name}-error`);
      error.textContent = key ? t(key) : "";
      error.hidden = !key;
      byId(name).setAttribute("aria-invalid", String(Boolean(key)));
    });
  }

  function renderFormStatus() {
    byId("form-status").textContent = state.statusKey ? t(state.statusKey) : "";
    byId("form-status").classList.toggle("is-error", state.statusKey === "formHasErrors");
  }

  function clearDraft() {
    state.draft = null;
    state.draftText = "";
    byId("draft-preview").textContent = "";
    byId("draft-result").hidden = true;
    byId("compose-email").hidden = true;
    byId("compose-email").removeAttribute("href");
  }

  function renderDraft() {
    if (!state.draft) return;
    const body = `${t("draftSenderName")}: ${state.draft.name}\n${t("draftSenderEmail")}: ${state.draft.email}\n\n${t("draftMessageLabel")}:\n${state.draft.message}`;
    state.draftText = `${t("draftSubject")}\n\n${body}`;
    byId("draft-preview").textContent = state.draftText;
    byId("draft-result").hidden = false;
    const recipient = approvedEmail();
    byId("recipient-notice").hidden = Boolean(recipient);
    const compose = byId("compose-email");
    compose.hidden = !recipient;
    if (recipient) {
      compose.href = `mailto:${encodeURIComponent(recipient)}?subject=${encodeURIComponent(t("draftSubject"))}&body=${encodeURIComponent(body)}`;
    } else {
      compose.removeAttribute("href");
    }
  }

  function prepareDraft(event) {
    event.preventDefault();
    clearDraft();
    const values = {};
    state.errors = {};
    fieldNames.forEach((name) => {
      const value = byId(name).value.trim();
      values[name] = value;
      byId(name).value = value;
      const error = fieldError(name, value);
      if (error) state.errors[name] = error;
    });
    renderErrors();
    const firstError = fieldNames.find((name) => state.errors[name]);
    if (firstError) {
      state.statusKey = "formHasErrors";
      renderFormStatus();
      byId(firstError).focus();
      return;
    }
    state.draft = values;
    state.statusKey = "draftReady";
    renderDraft();
    renderFormStatus();
  }

  function selectDraftText() {
    const selection = window.getSelection();
    if (selection) {
      const range = document.createRange();
      range.selectNodeContents(byId("draft-preview"));
      selection.removeAllRanges();
      selection.addRange(range);
    }
    byId("draft-preview").focus();
  }

  async function copyDraft() {
    if (!state.draftText) return;
    const text = state.draftText;
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(text);
      if (state.draftText !== text) return;
      state.statusKey = "draftCopied";
    } catch (_) {
      if (state.draftText !== text) return;
      selectDraftText();
      state.statusKey = "copyUnavailable";
    }
    renderFormStatus();
  }

  function resetPreferences() {
    try {
      window.localStorage.removeItem(storageKeys.language);
      window.localStorage.removeItem(storageKeys.theme);
    } catch (_) { /* Denied storage already uses the default preferences. */ }
    try {
      const url = new URL(window.location.href);
      url.searchParams.delete("lang");
      window.history.replaceState(null, "", url);
    } catch (_) { /* The default state remains usable without URL changes. */ }
    state.theme = "light";
    changeLanguage("ru", { persist: false, preservePosition: true });
    byId("interface-status").textContent = t("preferencesCleared");
  }

  function bindEvents() {
    document.querySelectorAll("[data-lang]").forEach((button) => {
      button.addEventListener("click", () => changeLanguage(button.dataset.lang, { updateUrl: true, announce: true, preservePosition: true }));
    });
    document.querySelectorAll("[data-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        if (!filters.includes(button.dataset.filter)) return;
        state.filter = button.dataset.filter;
        renderProjects();
      });
    });
    byId("theme-toggle").addEventListener("click", () => {
      state.theme = state.theme === "light" ? "dark" : "light";
      updateTheme();
      savePreference(storageKeys.theme, state.theme);
    });
    byId("menu-toggle").addEventListener("click", () => {
      state.menuOpen = !state.menuOpen;
      updateMenu();
    });
    byId("site-navigation").addEventListener("click", (event) => {
      const link = event.target.closest('a[href^="#"]');
      if (!link) return;
      closeMenu();
      if (window.innerWidth <= 1080) {
        event.preventDefault();
        followMobileSection(link);
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && state.menuOpen) closeMenu(true);
    });
    document.addEventListener("click", (event) => {
      if (state.menuOpen && !event.target.closest(".site-header")) closeMenu();
    });
    window.addEventListener("resize", () => {
      if (window.innerWidth > 1080 && state.menuOpen) closeMenu();
    });
    byId("draft-form").addEventListener("submit", prepareDraft);
    byId("draft-form").addEventListener("reset", () => {
      state.errors = {};
      clearDraft();
      state.statusKey = "formCleared";
      renderErrors();
      renderFormStatus();
    });
    fieldNames.forEach((name) => {
      byId(name).addEventListener("input", () => {
        clearDraft();
        state.statusKey = "";
        if (state.errors[name]) {
          const error = fieldError(name, byId(name).value.trim());
          if (error) state.errors[name] = error;
          else delete state.errors[name];
          renderErrors();
        }
        renderFormStatus();
      });
    });
    byId("copy-draft").addEventListener("click", copyDraft);
    byId("compose-email").addEventListener("click", () => {
      state.statusKey = "emailClientOpened";
      renderFormStatus();
    });
    byId("clear-preferences").addEventListener("click", resetPreferences);
  }

  function initialize() {
    let queryLanguage = "";
    try { queryLanguage = new URL(window.location.href).searchParams.get("lang"); } catch (_) { /* Default language. */ }
    state.language = languages.includes(queryLanguage) ? queryLanguage : readPreference(storageKeys.language, languages, "ru");
    state.theme = readPreference(storageKeys.theme, ["light", "dark"], "light");
    changeLanguage(state.language, { persist: false });
    bindEvents();
    byId("draft-fields").disabled = false;
    document.documentElement.classList.add("js");
    document.querySelectorAll("[data-enhance]").forEach((element) => { element.hidden = false; });
  }

  initialize();
})();
