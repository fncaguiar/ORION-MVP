import { useState, useCallback } from 'react';
import en from './locales/en.json';
import pt from './locales/pt.json';

const translations = { en, pt };

const LOCALE_KEY = 'orion_locale';

function getStoredLocale() {
  return localStorage.getItem(LOCALE_KEY) || 'en';
}

function t(locale, key) {
  return translations[locale]?.[key] ?? translations.en[key] ?? key;
}

let currentLocale = getStoredLocale();
let listeners = [];

function setLocale(newLocale) {
  currentLocale = newLocale;
  localStorage.setItem(LOCALE_KEY, newLocale);
  listeners.forEach(fn => fn(newLocale));
}

function useI18n() {
  const [locale, setLocaleState] = useState(currentLocale);

  const subscribe = useCallback((fn) => {
    listeners.push(fn);
    return () => { listeners = listeners.filter(l => l !== fn); };
  }, []);

  subscribe(setLocaleState);

  const translate = useCallback((key) => t(locale, key), [locale]);
  const setLang = useCallback((lang) => { setLocale(lang); }, []);
  const getLang = useCallback(() => locale, [locale]);

  return { t: translate, locale, setLocale: setLang, getLang };
}

export { getStoredLocale, setLocale, translations };
export default useI18n;
