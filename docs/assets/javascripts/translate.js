/*
 * Optional "Translate to French" switcher (free Google Website Translator widget).
 *
 * Privacy/design notes:
 *  - Nothing is sent to Google until the visitor explicitly clicks the FR button
 *    (the Google script is loaded lazily). The choice is remembered in localStorage.
 *  - Translation happens live in the browser; no French source files exist in the repo.
 *  - Code, commands and keys are marked "notranslate" so copy-paste examples stay intact.
 *  - A disclaimer is shown while translation is active: English is the authoritative version.
 */
(function () {
  var KEY = "doc-lang";
  var SRC = "en";
  var TARGET = "fr";
  var scriptRequested = false;

  // Elements that must never be translated (code samples, commands, keys, diagrams).
  var NO_TRANSLATE = "pre, code, kbd, .highlight, .mermaid, .md-logo, .md-header__title, [data-search-exclude]";

  function markNoTranslate() {
    document.querySelectorAll(NO_TRANSLATE).forEach(function (el) {
      el.classList.add("notranslate");
      el.setAttribute("translate", "no");
    });
  }

  function isFrench() {
    try { return localStorage.getItem(KEY) === TARGET; } catch (e) { return false; }
  }

  function setCookie() {
    // Cookie format used by the Google widget: /source/target
    document.cookie = "googtrans=/" + SRC + "/" + TARGET + "; path=/";
  }

  function clearCookie() {
    var past = "; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
    document.cookie = "googtrans=" + past;
    document.cookie = "googtrans=" + past + "; domain=" + location.hostname;
  }

  function loadGoogle() {
    if (scriptRequested) return;
    scriptRequested = true;

    var holder = document.createElement("div");
    holder.id = "google_translate_element";
    holder.className = "notranslate";
    document.body.appendChild(holder);

    window.__docTranslateInit = function () {
      new window.google.translate.TranslateElement(
        { pageLanguage: SRC, includedLanguages: TARGET, autoDisplay: false },
        "google_translate_element"
      );
    };
    var s = document.createElement("script");
    s.src = "https://translate.google.com/translate_a/element.js?cb=__docTranslateInit";
    s.async = true;
    s.onerror = function () { fail(); };
    document.head.appendChild(s);

    // If Google never translated the page (blocked script, offline, unsupported region), say so and revert.
    setTimeout(function () {
      if (!document.documentElement.classList.contains("translated-ltr") &&
          !document.documentElement.classList.contains("translated-rtl")) fail();
    }, 10000);
  }

  function fail() {
    if (!isFrench()) return;
    try { localStorage.removeItem(KEY); } catch (e) {}
    clearCookie();
    showNotice(false);
    var n = document.createElement("div");
    n.className = "notranslate-notice";
    n.setAttribute("translate", "no");
    n.textContent = "Translation is unavailable (Google Translate could not be loaded in this browser or network). Showing English.";
    document.body.appendChild(n);
    setTimeout(function () { n.remove(); }, 8000);
    updateButton();
  }

  function showNotice(show) {
    var n = document.getElementById("translate-notice");
    if (!show) { if (n) n.remove(); return; }
    if (n) return;
    n = document.createElement("div");
    n.id = "translate-notice";
    n.className = "notranslate-notice";
    n.innerHTML =
      '<span translate="yes">Traduit automatiquement par Google Translate. ' +
      "La version anglaise fait foi.</span> " +
      '<button type="button" class="translate-notice__btn" translate="no">Show original (EN)</button>';
    n.querySelector("button").addEventListener("click", function () { switchTo(SRC); });
    document.body.appendChild(n);
  }

  function updateButton() {
    var fr = isFrench();
    document.querySelectorAll("#translate-select [data-lang]").forEach(function (a) {
      var on = a.getAttribute("data-lang") === (fr ? TARGET : SRC);
      a.setAttribute("aria-current", on ? "true" : "false");
      a.classList.toggle("translate-active", on);
    });
  }

  function switchTo(lang) {
    if (lang === TARGET) {
      try { localStorage.setItem(KEY, TARGET); } catch (e) {}
      setCookie();
      // Reload so the widget initialises cleanly with the cookie set.
      location.reload();
    } else {
      try { localStorage.removeItem(KEY); } catch (e) {}
      clearCookie();
      location.reload(); // restores the untouched English DOM
    }
  }

  // Material-style language dropdown (globe icon + list) built from the theme's md-select component.
  function addButton() {
    if (document.getElementById("translate-select")) return;
    var inner = document.querySelector(".md-header__inner");
    if (!inner) return;

    var wrap = document.createElement("div");
    wrap.id = "translate-select";
    wrap.className = "md-header__option notranslate";
    wrap.setAttribute("translate", "no");
    wrap.innerHTML =
      '<div class="md-select">' +
      '<button class="md-header__button md-icon" aria-label="Select language" title="Language">' +
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="m12.87 15.07-2.54-2.51.03-.03A17.5 17.5 0 0 0 14.07 6H17V4h-7V2H8v2H1v2h11.17C11.5 7.92 10.44 9.75 9 11.35 8.07 10.32 7.3 9.19 6.69 8h-2c.73 1.63 1.73 3.17 2.98 4.56l-5.09 5.02L4 19l5-5 3.11 3.11zM18.5 10h-2L12 22h2l1.12-3h4.75L21 22h2zm-2.62 7 1.62-4.33L19.12 17z"/></svg>' +
      '</button>' +
      '<div class="md-select__inner"><ul class="md-select__list">' +
      '<li class="md-select__item"><a href="#" class="md-select__link" data-lang="en" hreflang="en">English</a></li>' +
      '<li class="md-select__item"><a href="#" class="md-select__link" data-lang="fr" hreflang="fr">Fran\u00e7ais <small>(auto)</small></a></li>' +
      '</ul></div></div>';

    wrap.querySelectorAll("[data-lang]").forEach(function (a) {
      a.addEventListener("click", function (ev) {
        ev.preventDefault();
        var lang = a.getAttribute("data-lang");
        if ((lang === TARGET) !== isFrench()) switchTo(lang);
      });
    });

    var anchor = inner.querySelector("[data-md-component='search']") || inner.querySelector(".md-search");
    if (anchor) inner.insertBefore(wrap, anchor); else inner.appendChild(wrap);
    updateButton();
  }

  // Runs on first load and after every instant navigation.
  window.document$.subscribe(function () {
    addButton();
    markNoTranslate();
    if (isFrench()) {
      setCookie();
      loadGoogle();
      showNotice(true);
    }
  });
})();
