const LOCALE_CONFIG = {
    en: {
        moment: "en",
        datepicker: {
            language: "en",
            format: "mm/dd/yyyy",
            placeholder: "Pick a date",
        },
    },
    zh: {
        moment: "zh-cn",
        datepicker: {
            language: "zh-CN",
            format: "yyyy-mm-dd",
            placeholder: "选择日期",
        },
    },
};


function getLocaleKey(locale) {
    return locale && locale.startsWith("zh") ? "zh" : "en";
}


function formatTimestamps() {
    document.querySelectorAll(".js-timestamp").forEach(function (el) {
        const ts = el.getAttribute("data-timestamp");
        if (!ts) {
            return;
        }
        const localized = moment(ts);
        el.textContent = localized.format("LLL");
    });
}


function initDatepicker(locale) {
    const key = getLocaleKey(locale);
    const config = LOCALE_CONFIG[key].datepicker;

    const $datepicker = $(".datepicker");
    if (!$datepicker.length || typeof $datepicker.datepicker !== "function") {
        return;
    }

    try {
        $datepicker.datepicker("destroy");
    } catch (error) {
        // Destroy may fail if the picker was never initialized; ignore.
    }

    $datepicker
        .attr("placeholder", config.placeholder)
        .datepicker({
            format: config.format,
            language: config.language,
            autoclose: true,
            todayHighlight: true,
        });
}


function refreshDynamicContent() {
    formatTimestamps();
}


function applyLocale(locale) {
    const key = getLocaleKey(locale);
    const config = LOCALE_CONFIG[key];

    document.body.dataset.locale = locale;
    document.body.dataset.momentLocale = config.moment;
    document.body.dataset.datepickerLanguage = config.datepicker.language;
    document.body.dataset.datepickerFormat = config.datepicker.format;
    document.body.dataset.datepickerPlaceholder = config.datepicker.placeholder;

    moment.locale(config.moment);
    refreshDynamicContent();
    initDatepicker(locale);
}


function handlePartialInject(html) {
    const spaContainer = document.getElementById("spa-container");
    const exploreList = document.getElementById("explore-list");

    if (exploreList) {
        exploreList.outerHTML = html;
    } else if (spaContainer) {
        spaContainer.innerHTML = html;
    }

    refreshDynamicContent();
}


function initSpa() {
    const spaContainer = document.getElementById("spa-container");
    if (!spaContainer) {
        return;
    }

    document.addEventListener("click", function (evt) {
        const link = evt.target.closest(".js-explore-link");
        if (!link) {
            return;
        }

        evt.preventDefault();
        fetch("/explore?partial=1&page=1")
            .then(function (res) {
                return res.text();
            })
            .then(handlePartialInject)
            .catch(function (err) {
                console.error("Failed to load explore partial", err);
            });
    });

    document.addEventListener("click", function (evt) {
        const pageLink = evt.target.closest(".js-explore-page");
        if (!pageLink) {
            return;
        }

        evt.preventDefault();
        const page = pageLink.getAttribute("data-page") || "1";
        fetch("/explore?partial=1&page=" + encodeURIComponent(page))
            .then(function (res) {
                return res.text();
            })
            .then(handlePartialInject)
            .catch(function (err) {
                console.error("Failed to load explore page", err);
            });
    });
}


function initLocaleSwitcher() {
    document.addEventListener("click", function (evt) {
        const btn = evt.target.closest(".js-set-locale");
        if (!btn) {
            return;
        }

        const lang = btn.getAttribute("data-lang") || "en";

        fetch("/set_locale/" + encodeURIComponent(lang), {
            method: "POST",
            headers: {
                "X-Requested-With": "XMLHttpRequest",
            },
        })
            .then(function (res) {
                return res.json();
            })
            .then(function (data) {
                if (!data.ok) {
                    console.error("Failed to set locale", data);
                    return;
                }

                applyLocale(data.locale);
            })
            .catch(function (err) {
                console.error("Error setting locale", err);
            });
    });
}


document.addEventListener("DOMContentLoaded", function () {
    const body = document.body;
    const initialLocale = body.dataset.locale || "en";

    applyLocale(initialLocale);
    initSpa();
    initLocaleSwitcher();
});
