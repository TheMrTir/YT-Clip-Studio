/**
 * Клиентская логика YT Clip Studio.
 */

const I18N = {
  ru: {
    loadBtn: "Загрузить",
    loadingBtn: "Анализ...",
    pasteBtn: "Вставить",
    urlPlaceholder: "Вставьте сюда ссылку на видео YouTube...",
    hotkeys: "Пробел · I · O · ←/→",
    startLabel: "Начало",
    endLabel: "Конец",
    fromPlayer: "Из плеера",
    fileNameLabel: "Имя файла",
    fileNamePlaceholderAuto: "Автоматически из таймкодов (00-01-30_00-02-30)",
    fileNamePlaceholderFlat: "Автоматически из названия и таймкодов",
    qualityLabel: "Качество / Формат",
    loadVideoFirst: "Сначала загрузите видео",
    fastMode: "Быстрый режим",
    accurateMode: "Точный (до секунды)",
    fastHint: "Без перекодировки: старт по ближайшему ключевому кадру с точной синхронизацией видео и звука.",
    accurateHint: "Точная обрезка до секунды с перекодировкой FFmpeg (работает медленнее).",
    addClip: "+ Добавить фрагмент",
    downloadFull: "Скачать полное видео",
    clipsTitle: "Фрагменты",
    clipsSubEmpty: "Добавьте отрезки слева",
    clipsSubNone: "Ничего не выбрано",
    selectAll: "Выбрать все",
    selectedBtn: (n) => `Выбранные (${n})`,
    downloadAll: "Скачать все",
    clipsEmptyRow: "Список фрагментов пуст",
    queueTitle: "Очередь загрузок",
    queueIdle: "Нет активных загрузок",
    queueTotal: (n) => `Задач: ${n}`,
    queueActive: (n) => `Активно: ${n}`,
    clearFinished: "Очистить завершенные",
    queueEmptyRow: "Активные и завершенные загрузки появятся здесь",
    settingsTitle: "Настройки",
    settingsTooltip: "Настройки",
    tabGeneral: "Основные",
    tabChannels: "Каналы",
    saveFolder: "Папка сохранения",
    browse: "Обзор",
    appFolderBtn: "В папку программы",
    open: "Открыть",
    organizeFoldersLabel: "Сортировать по папкам: Канал / Видео / Фрагменты",
    ffmpegFolder: "Папка с ffmpeg.exe (опционально, иначе берется встроенный)",
    ffmpegPlaceholder: "Пусто = встроенный или PATH",
    threadsLabel: "Потоки скачивания",
    threadOpt: (n) => (n === 1 ? "1 поток" : `${n} потока`),
    avgSpeedLabel: "Средняя скорость (прогноз)",
    languageLabel: "Язык интерфейса",
    themeLabel: "Палитра оформления",
    themeSteel: "Холодная сталь",
    themeWarm: "Тёплый графит",
    themeLight: "Светлая тема",
    ytdlpCoreLabel: "Ядро загрузчика (yt-dlp)",
    updateYtdlpBtn: "Обновить yt-dlp",
    updatingYtdlpBtn: "Обновление...",
    cancel: "Отмена",
    save: "Сохранить",
    ffmpegOk: "FFmpeg",
    ffmpegMissing: "Нет FFmpeg",
    ffmpegMissingTitle: "Нажмите, чтобы указать путь к ffmpeg.exe",
    directStream: "Прямой поток",
    modeFastTag: "Быстро",
    modeAccTag: "Точно",
    fullTag: "Полное",
    doneWord: "Готово",
    previewTitle: "Предпросмотр",
    downloadTitle: "Скачать",
    deleteTitle: "Удалить",
    removeTitle: "Убрать",
    folderBtn: "Папка",
    intervalErr: "Ошибка интервала",
    channelsTitle: "Сохраненные каналы",
    addBtn: "Добавить",
    addingBtn: "...",
    addChannelLabel: "Добавить канал (@имя, ссылка на канал или на любое его видео)",
    addChannelPlaceholder: "https://youtube.com/@канал или @имя",
    noChannelsHint: "Нет сохраненных каналов. Вставьте ссылку на канал или видео выше, чтобы добавить его.",
    noChannelsModal: "Список каналов пуст.",
    backChannels: "← Каналы",
    backPlaylists: "← Плейлисты",
    backToBrowserBtn: "← Каналы",
    tabVideos: "Видео",
    tabShorts: "Шортсы",
    tabStreams: "Трансляции",
    tabPlaylists: "Плейлисты",
    searchBtn: "Найти",
    searchPlaceholder: "Поиск любого видео по каналу...",
    playlistUrlPlaceholder: "Фильтр по названию или ссылка на плейлист (list=...) + Найти",
    playlistFilterPlaceholder: "Быстрый фильтр по названию...",
    loadingList: "Загрузка списка...",
    emptyChannelList: "Ничего не найдено",
    loadMoreBtn: "Загрузить еще 30",
    playlistLabel: "Плейлист",
    viewsWord: "просм.",
    overallStatus: (run, max, act) => `Потоки: ${run}/${max} · В очереди: ${act}`,
    clipsSummary: (n, size, eta) => `${n} отр. · ~${size} · ~${eta}`,
    statuses: {
      queued: "Ожидание",
      downloading: "Загрузка",
      processing: "FFmpeg",
      completed: "Готово",
      cancelled: "Отменено",
      error: "Ошибка",
    },
    units: { kb: "КБ", mb: "МБ", gb: "ГБ", mbps: "МБ/с", sec: "сек", m: "м", s: "с", h: "ч" },
    notices: {
      enterUrl: "Введите ссылку на видео YouTube.",
      analyzing: "Получаем информацию о видео...",
      saved: "Настройки сохранены.",
      pasteManual: "Вставьте ссылку в поле через Ctrl+V.",
      badTimecodes: "Укажите корректные таймкоды (например, 01:15 или 00:01:15).",
      endBeforeStart: "Таймкод конца должен быть больше таймкода начала.",
      exceedsDur: "Конечный таймкод превышает длительность видео.",
      previewWrongVideo: "Для предпросмотра этого фрагмента загрузите его ссылку в плеер.",
      embedBlocked: (code) => `Встраивание видео запрещено автором (код ${code}). Включен резервный прямой поток.`,
      channelAdded: (name) => `Канал «${name}» сохранен.`,
      ytdlpUpdated: (v) => `yt-dlp успешно обновлен до версии ${v}.`,
      ytdlpLatest: (v) => `yt-dlp уже актуальной версии (${v}).`,
    },
    qLabels: {
      "360p": "360p (легкое)",
      "1080p": "1080p Full HD",
      "1080p60": "1080p 60fps",
      "1440p": "2K (1440p)",
      "2160p": "4K (2160p)",
      "720p": "720p HD",
      "480p": "480p SD",
      audio_mp3: "Только аудио (MP3 192 kbps)",
      audio_m4a: "Только аудио (M4A оригинал)",
    },
  },
  en: {
    loadBtn: "Load",
    loadingBtn: "Loading...",
    pasteBtn: "Paste",
    urlPlaceholder: "Paste a YouTube video link here...",
    hotkeys: "Space · I · O · ←/→",
    startLabel: "Start",
    endLabel: "End",
    fromPlayer: "From player",
    fileNameLabel: "File name",
    fileNamePlaceholderAuto: "Auto from timecodes (00-01-30_00-02-30)",
    fileNamePlaceholderFlat: "Auto from title and timecodes",
    qualityLabel: "Quality / Format",
    loadVideoFirst: "Load a video first",
    fastMode: "Fast mode",
    accurateMode: "Accurate (frame-exact)",
    fastHint: "No re-encoding: starts at nearest keyframe with exact audio/video sync.",
    accurateHint: "Exact second-level cut with FFmpeg re-encoding (slower).",
    addClip: "+ Add clip",
    downloadFull: "Download full video",
    clipsTitle: "Clips",
    clipsSubEmpty: "Add clips on the left",
    clipsSubNone: "Nothing selected",
    selectAll: "Select all",
    selectedBtn: (n) => `Selected (${n})`,
    downloadAll: "Download all",
    clipsEmptyRow: "Clip list is empty",
    queueTitle: "Download queue",
    queueIdle: "No active downloads",
    queueTotal: (n) => `Tasks: ${n}`,
    queueActive: (n) => `Active: ${n}`,
    clearFinished: "Clear finished",
    queueEmptyRow: "Active and finished downloads will appear here",
    settingsTitle: "Settings",
    settingsTooltip: "Settings",
    tabGeneral: "General",
    tabChannels: "Channels",
    saveFolder: "Save folder",
    browse: "Browse",
    appFolderBtn: "App folder",
    open: "Open",
    organizeFoldersLabel: "Organize into folders: Channel / Video / Clips",
    ffmpegFolder: "ffmpeg.exe folder (optional, built-in used otherwise)",
    ffmpegPlaceholder: "Empty = built-in or PATH",
    threadsLabel: "Download threads",
    threadOpt: (n) => (n === 1 ? "1 thread" : `${n} threads`),
    avgSpeedLabel: "Average speed (estimate)",
    languageLabel: "Interface language",
    themeLabel: "Color theme",
    themeSteel: "Cold Steel",
    themeWarm: "Warm Umber",
    themeLight: "Light Theme",
    ytdlpCoreLabel: "Downloader core (yt-dlp)",
    updateYtdlpBtn: "Update yt-dlp",
    updatingYtdlpBtn: "Updating...",
    cancel: "Cancel",
    save: "Save",
    ffmpegOk: "FFmpeg",
    ffmpegMissing: "No FFmpeg",
    ffmpegMissingTitle: "Click to specify ffmpeg.exe folder",
    directStream: "Direct Stream",
    modeFastTag: "Fast",
    modeAccTag: "Exact",
    fullTag: "Full",
    doneWord: "Done",
    previewTitle: "Preview",
    downloadTitle: "Download",
    deleteTitle: "Delete",
    removeTitle: "Remove",
    folderBtn: "Folder",
    intervalErr: "Invalid range",
    channelsTitle: "Saved channels",
    addBtn: "Add",
    addingBtn: "...",
    addChannelLabel: "Add channel (@handle, channel link, or any video link)",
    addChannelPlaceholder: "https://youtube.com/@channel or @handle",
    noChannelsHint: "No saved channels yet. Paste a channel or video link above to save it.",
    noChannelsModal: "No saved channels.",
    backChannels: "← Channels",
    backPlaylists: "← Playlists",
    backToBrowserBtn: "← Channels",
    tabVideos: "Videos",
    tabShorts: "Shorts",
    tabStreams: "Live",
    tabPlaylists: "Playlists",
    searchBtn: "Search",
    searchPlaceholder: "Search any video on this channel...",
    playlistUrlPlaceholder: "Filter by name or paste playlist URL (list=...) + Search",
    playlistFilterPlaceholder: "Quick filter by title...",
    loadingList: "Loading list...",
    emptyChannelList: "Nothing found",
    loadMoreBtn: "Load 30 more",
    playlistLabel: "Playlist",
    viewsWord: "views",
    overallStatus: (run, max, act) => `Threads: ${run}/${max} · Queued: ${act}`,
    clipsSummary: (n, size, eta) => `${n} clip(s) · ~${size} · ~${eta}`,
    statuses: {
      queued: "Queued",
      downloading: "Downloading",
      processing: "FFmpeg",
      completed: "Done",
      cancelled: "Cancelled",
      error: "Error",
    },
    units: { kb: "KB", mb: "MB", gb: "GB", mbps: "MB/s", sec: "sec", m: "m", s: "s", h: "h" },
    notices: {
      enterUrl: "Enter a YouTube video link.",
      analyzing: "Fetching video metadata...",
      saved: "Settings saved.",
      pasteManual: "Paste the link using Ctrl+V.",
      badTimecodes: "Enter valid timecodes (e.g. 01:15 or 00:01:15).",
      endBeforeStart: "End timecode must be greater than Start.",
      exceedsDur: "End timecode exceeds video duration.",
      previewWrongVideo: "Load this clip's video link into the player to preview it.",
      embedBlocked: (code) => `Embedding disabled by owner (code ${code}). Switched to Direct Stream.`,
      channelAdded: (name) => `Channel "${name}" saved.`,
      ytdlpUpdated: (v) => `yt-dlp updated to version ${v}.`,
      ytdlpLatest: (v) => `yt-dlp is already up to date (${v}).`,
    },
    qLabels: {
      "360p": "360p (light)",
      "1080p": "1080p Full HD",
      "1080p60": "1080p 60fps",
      "1440p": "2K (1440p)",
      "2160p": "4K (2160p)",
      "720p": "720p HD",
      "480p": "480p SD",
      audio_mp3: "Audio only (MP3 192 kbps)",
      audio_m4a: "Audio only (M4A original)",
    },
  },
  pl: {
    loadBtn: "Załaduj",
    loadingBtn: "Analiza...",
    pasteBtn: "Wklej",
    urlPlaceholder: "Wklej tutaj link do wideo YouTube...",
    hotkeys: "Spacja · I · O · ←/→",
    startLabel: "Początek",
    endLabel: "Koniec",
    fromPlayer: "Z odtwarzacza",
    fileNameLabel: "Nazwa pliku",
    fileNamePlaceholderAuto: "Automatycznie z kodów czasu (00-01-30_00-02-30)",
    fileNamePlaceholderFlat: "Automatycznie z tytułu i kodów czasu",
    qualityLabel: "Jakość / Format",
    loadVideoFirst: "Najpierw załaduj wideo",
    fastMode: "Tryb szybki",
    accurateMode: "Dokładny (co do sekundy)",
    fastHint: "Bez ponownego kodowania: start od najbliższej klatki kluczowej z pełną synchronizacją obrazu i dźwięku.",
    accurateHint: "Dokładne cięcie co do sekundy z ponownym kodowaniem FFmpeg (wolniejsze).",
    addClip: "+ Dodaj fragment",
    downloadFull: "Pobierz całe wideo",
    clipsTitle: "Fragmenty",
    clipsSubEmpty: "Dodaj fragmenty po lewej",
    clipsSubNone: "Nic nie zaznaczono",
    selectAll: "Zaznacz wszystko",
    selectedBtn: (n) => `Zaznaczone (${n})`,
    downloadAll: "Pobierz wszystkie",
    clipsEmptyRow: "Lista fragmentów jest pusta",
    queueTitle: "Kolejka pobierania",
    queueIdle: "Brak aktywnych pobrań",
    queueTotal: (n) => `Zadania: ${n}`,
    queueActive: (n) => `Aktywne: ${n}`,
    clearFinished: "Wyczyść ukończone",
    queueEmptyRow: "Aktywne i ukończone pobierania pojawią się tutaj",
    settingsTitle: "Ustawienia",
    settingsTooltip: "Ustawienia",
    tabGeneral: "Ogólne",
    tabChannels: "Kanały",
    saveFolder: "Folder zapisu",
    browse: "Przeglądaj",
    appFolderBtn: "Folder programu",
    open: "Otwórz",
    organizeFoldersLabel: "Sortuj do folderów: Kanał / Wideo / Fragmenty",
    ffmpegFolder: "Folder z ffmpeg.exe (opcjonalnie, inaczej używany wbudowany)",
    ffmpegPlaceholder: "Puste = wbudowany lub PATH",
    threadsLabel: "Wątki pobierania",
    threadOpt: (n) => (n === 1 ? "1 wątek" : `${n} wątki`),
    avgSpeedLabel: "Średnia prędkość (prognoza)",
    languageLabel: "Język interfejsu",
    themeLabel: "Motyw kolorystyczny",
    themeSteel: "Chłodna stal",
    themeWarm: "Ciepły grafit",
    themeLight: "Jasny motyw",
    ytdlpCoreLabel: "Silnik pobierania (yt-dlp)",
    updateYtdlpBtn: "Aktualizuj yt-dlp",
    updatingYtdlpBtn: "Aktualizacja...",
    cancel: "Anuluj",
    save: "Zapisz",
    ffmpegOk: "FFmpeg",
    ffmpegMissing: "Brak FFmpeg",
    ffmpegMissingTitle: "Kliknij, aby wskazać folder z ffmpeg.exe",
    directStream: "Strumień bezpośredni",
    modeFastTag: "Szybko",
    modeAccTag: "Dokładnie",
    fullTag: "Całość",
    doneWord: "Gotowe",
    previewTitle: "Podgląd",
    downloadTitle: "Pobierz",
    deleteTitle: "Usuń",
    removeTitle: "Usuń z listy",
    folderBtn: "Folder",
    intervalErr: "Błędny zakres",
    channelsTitle: "Zapisane kanały",
    addBtn: "Dodaj",
    addingBtn: "...",
    addChannelLabel: "Dodaj kanał (@nazwa, link do kanału lub dowolnego wideo)",
    addChannelPlaceholder: "https://youtube.com/@kanał lub @nazwa",
    noChannelsHint: "Brak zapisanych kanałów. Wklej powyżej link do kanału lub filmu.",
    noChannelsModal: "Lista kanałów jest pusta.",
    backChannels: "← Kanały",
    backPlaylists: "← Playlisty",
    backToBrowserBtn: "← Kanały",
    tabVideos: "Wideo",
    tabShorts: "Shorts",
    tabStreams: "Transmisje",
    tabPlaylists: "Playlisty",
    searchBtn: "Szukaj",
    searchPlaceholder: "Szukaj dowolnego filmu na kanale...",
    playlistUrlPlaceholder: "Filtruj nazwę lub wklej link playlisty (list=...) + Szukaj",
    playlistFilterPlaceholder: "Szybki filtr po nazwie...",
    loadingList: "Ładowanie listy...",
    emptyChannelList: "Nic nie znaleziono",
    loadMoreBtn: "Załaduj kolejne 30",
    playlistLabel: "Playlista",
    viewsWord: "wyśw.",
    overallStatus: (run, max, act) => `Wątki: ${run}/${max} · W kolejce: ${act}`,
    clipsSummary: (n, size, eta) => `${n} fragm. · ~${size} · ~${eta}`,
    statuses: {
      queued: "Oczekuje",
      downloading: "Pobieranie",
      processing: "FFmpeg",
      completed: "Gotowe",
      cancelled: "Anulowano",
      error: "Błąd",
    },
    units: { kb: "KB", mb: "MB", gb: "GB", mbps: "MB/s", sec: "sek", m: "m", s: "s", h: "h" },
    notices: {
      enterUrl: "Wpisz link do wideo YouTube.",
      analyzing: "Pobieranie informacji o wideo...",
      saved: "Ustawienia zapisane.",
      pasteManual: "Wklej link skrótem Ctrl+V.",
      badTimecodes: "Podaj poprawne kody czasu (np. 01:15 lub 00:01:15).",
      endBeforeStart: "Czas końcowy musi być większy niż początkowy.",
      exceedsDur: "Czas końcowy przekracza długość wideo.",
      previewWrongVideo: "Załaduj link tego wideo do odtwarzacza, aby obejrzeć podgląd.",
      embedBlocked: (code) => `Osadzanie zablokowane przez autora (kod ${code}). Włączono strumień bezpośredni.`,
      channelAdded: (name) => `Kanał „${name}” został zapisany.`,
      ytdlpUpdated: (v) => `yt-dlp zaktualizowano do wersji ${v}.`,
      ytdlpLatest: (v) => `yt-dlp jest już aktualny (${v}).`,
    },
    qLabels: {
      "360p": "360p (lekkie)",
      "1080p": "1080p Full HD",
      "1080p60": "1080p 60fps",
      "1440p": "2K (1440p)",
      "2160p": "4K (2160p)",
      "720p": "720p HD",
      "480p": "480p SD",
      audio_mp3: "Tylko audio (MP3 192 kbps)",
      audio_m4a: "Tylko audio (M4A oryginał)",
    },
  },
};

const state = {
  videoInfo: null,
  settings: null,
  defaultDownloadDir: "",
  ytdlpVersion: "",
  ffmpegStatus: null,
  accurateCut: false,
  clips: [],
  queueSnapshot: null,
  lang: "ru",
  theme: "steel",

  playerMode: "yt",
  ytPlayer: null,
  ytApiReady: false,
  ytPlayerReady: false,
  directStreamLoadedFor: null,
  previewRange: null,
  ws: null,

  channels: [],
  activeChannel: null,
  channelTab: "videos",
  channelItems: [],
  channelNextStart: 1,
  channelHasMore: false,
  channelSearchQuery: "",
  activePlaylist: null,
  playlistItems: [],
  playlistNextStart: 1,
  playlistHasMore: false,
  playlistFilterText: "",
};

const $ = (id) => document.getElementById(id);
const tr = () => I18N[state.lang] || I18N.ru;

function translateQualityLabel(opt) {
  if (!opt) return "";
  return tr().qLabels[opt.id] || opt.label || opt.id;
}

function applyTheme(theme) {
  const valid = ["steel", "warm", "light"].includes(theme) ? theme : "steel";
  state.theme = valid;
  document.documentElement.setAttribute("data-theme", valid);
}

function updateClipNamePlaceholder() {
  const t = tr();
  const org = $("organizeFoldersCheck") ? $("organizeFoldersCheck").checked : true;
  $("clipNameInput").placeholder = org ? t.fileNamePlaceholderAuto : t.fileNamePlaceholderFlat;
}

function applyLanguage(lang) {
  const valid = ["ru", "en", "pl"].includes(lang) ? lang : "ru";
  state.lang = valid;
  document.documentElement.lang = valid;
  const t = tr();

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key && typeof t[key] === "string") {
      el.textContent = t[key];
    }
  });

  $("urlInput").placeholder = t.urlPlaceholder;
  $("ffmpegDirInput").placeholder = t.ffmpegPlaceholder;
  $("toggleSettingsBtn").title = t.settingsTooltip;
  $("hubAddChannelInput").placeholder = t.addChannelPlaceholder;
  $("modalAddChannelInput").placeholder = t.addChannelPlaceholder;
  $("playlistFilterInput").placeholder = t.playlistFilterPlaceholder;
  updateClipNamePlaceholder();
  updateSearchPlaceholder();

  const wSel = $("maxWorkersSelect");
  Array.from(wSel.options).forEach((opt) => {
    opt.textContent = t.threadOpt(Number(opt.value));
  });

  const qSel = $("qualitySelect");
  if (!state.videoInfo) {
    if (qSel.options.length) qSel.options[0].textContent = t.loadVideoFirst;
  } else {
    Array.from(qSel.options).forEach((optEl) => {
      const qObj = state.videoInfo.quality_options.find((q) => q.id === optEl.value);
      if (qObj) optEl.textContent = translateQualityLabel(qObj);
    });
  }

  $("switchPlayerModeBtn").textContent =
    state.playerMode === "direct" ? t.directStream : "YouTube IFrame";

  if (state.settings) {
    $("savedSpeedLabel").textContent = `${state.settings.last_avg_speed_mbps} ${t.units.mbps}`;
  }

  renderFfmpegBadge();
  updateCutHintText();
  updateLiveEstimate();
  renderChannelsCatalog();
  renderModalChannelsList();
  renderChannelItems();
  renderClipsList();
  if (state.queueSnapshot) renderQueue(state.queueSnapshot);
  else $("queueList").innerHTML = `<div class="empty-row">${t.queueEmptyRow}</div>`;
}

function updateSearchPlaceholder() {
  const t = tr();
  $("channelSearchInput").placeholder =
    state.channelTab === "playlists" ? t.playlistUrlPlaceholder : t.searchPlaceholder;
}

// ---------------- Утилиты времени и форматирования ----------------

function formatTimecode(seconds) {
  const sTotal = Math.max(0, Math.floor(Number(seconds) || 0));
  const h = Math.floor(sTotal / 3600);
  const m = Math.floor((sTotal % 3600) / 60);
  const s = sTotal % 60;
  return [h, m, s].map((v) => String(v).padStart(2, "0")).join(":");
}

function parseTimecode(str) {
  const clean = String(str || "").trim();
  if (!clean) return null;
  const parts = clean.split(":");
  let sec = NaN;
  if (parts.length === 1) {
    sec = Number(parts[0].replace(",", "."));
  } else if (parts.length === 2) {
    sec = Number(parts[0]) * 60 + Number(parts[1].replace(",", "."));
  } else if (parts.length === 3) {
    sec = Number(parts[0]) * 3600 + Number(parts[1]) * 60 + Number(parts[2].replace(",", "."));
  }
  if (!Number.isFinite(sec) || sec < 0) return null;
  return sec;
}

function formatBytes(bytes) {
  const u = tr().units;
  if (!bytes || bytes <= 0) return `0 ${u.mb}`;
  const mb = bytes / (1024 * 1024);
  if (mb >= 1024) return `${(mb / 1024).toFixed(2)} ${u.gb}`;
  if (mb >= 10) return `${mb.toFixed(0)} ${u.mb}`;
  if (mb >= 1) return `${mb.toFixed(1)} ${u.mb}`;
  return `${Math.round(bytes / 1024)} ${u.kb}`;
}

function formatViews(count) {
  if (!count || count <= 0) return "";
  const w = tr().viewsWord;
  if (count >= 1_000_000) return `${(count / 1_000_000).toFixed(1)}M ${w}`;
  if (count >= 1_000) return `${Math.round(count / 1_000)}K ${w}`;
  return `${count} ${w}`;
}

function formatEta(sec) {
  const u = tr().units;
  if (sec === null || sec === undefined || !Number.isFinite(sec)) return "—";
  const s = Math.max(0, Math.round(sec));
  if (s < 60) return `${s} ${u.sec}`;
  const m = Math.floor(s / 60);
  const rem = s % 60;
  if (m < 60) return `${m}${u.m} ${String(rem).padStart(2, "0")}${u.s}`;
  const h = Math.floor(m / 60);
  return `${h}${u.h} ${String(m % 60).padStart(2, "0")}${u.m}`;
}

function showNotice(message, type = "info") {
  const box = $("globalNotice");
  if (!message) {
    box.className = "notice hidden";
    box.textContent = "";
    return;
  }
  box.className = `notice ${type}`;
  box.textContent = message;
}

async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `HTTP ${res.status}`);
  }
  return data;
}

// ---------------- Каналы и плейлисты ----------------

async function loadChannels() {
  try {
    const data = await apiFetch("/api/channels");
    state.channels = data.channels || [];
    renderChannelsCatalog();
    renderModalChannelsList();
  } catch (err) {
    showNotice(err.message, "error");
  }
}

async function addChannelFromInput(inputEl, btnEl) {
  const raw = inputEl.value.trim();
  if (!raw) return;

  btnEl.disabled = true;
  const origTxt = btnEl.textContent;
  btnEl.textContent = tr().addingBtn;
  try {
    const res = await apiFetch("/api/channels", {
      method: "POST",
      body: JSON.stringify({ url: raw }),
    });
    state.channels = res.channels || [];
    inputEl.value = "";
    renderChannelsCatalog();
    renderModalChannelsList();
    showNotice(tr().notices.channelAdded(res.channel.title), "info");
  } catch (err) {
    showNotice(err.message, "error");
  } finally {
    btnEl.disabled = false;
    btnEl.textContent = origTxt;
  }
}

async function removeChannelById(channelId) {
  try {
    const res = await apiFetch(`/api/channels/${channelId}`, { method: "DELETE" });
    state.channels = res.channels || [];
    if (state.activeChannel && state.activeChannel.id === channelId) {
      closeActiveChannel();
    }
    renderChannelsCatalog();
    renderModalChannelsList();
  } catch (err) {
    showNotice(err.message, "error");
  }
}

function renderChannelsCatalog() {
  const t = tr();
  $("channelsCountBadge").textContent = String(state.channels.length);
  const grid = $("channelsGrid");
  grid.innerHTML = "";

  if (!state.channels.length) {
    grid.innerHTML = `<div class="hub-empty-msg">${t.noChannelsHint}</div>`;
    return;
  }

  state.channels.forEach((ch) => {
    const card = document.createElement("div");
    card.className = "channel-card";
    const initial = escapeHtml((ch.title || "Y").slice(0, 1).toUpperCase());
    const avatarHtml = ch.avatar
      ? `<img class="channel-avatar" src="${escapeHtml(ch.avatar)}" alt="" />`
      : `<div class="channel-avatar">${initial}</div>`;

    card.innerHTML = `
      ${avatarHtml}
      <div class="channel-card-info">
        <div class="channel-card-name" title="${escapeHtml(ch.title)}">${escapeHtml(ch.title)}</div>
        <div class="channel-card-sub">${escapeHtml(ch.handle || ch.url)}</div>
      </div>
      <button class="btn btn-xs btn-flat btn-danger btn-del-ch" type="button" title="${t.deleteTitle}">✕</button>
    `;

    card.querySelector(".btn-del-ch").addEventListener("click", (e) => {
      e.stopPropagation();
      removeChannelById(ch.id);
    });

    card.addEventListener("click", () => openChannel(ch));
    grid.appendChild(card);
  });
}

function renderModalChannelsList() {
  const t = tr();
  const list = $("modalChannelsList");
  list.innerHTML = "";
  if (!state.channels.length) {
    list.innerHTML = `<div class="empty-row">${t.noChannelsModal}</div>`;
    return;
  }

  state.channels.forEach((ch) => {
    const row = document.createElement("div");
    row.className = "modal-channel-row";
    const initial = escapeHtml((ch.title || "Y").slice(0, 1).toUpperCase());
    const avatarHtml = ch.avatar
      ? `<img src="${escapeHtml(ch.avatar)}" alt="" />`
      : `<div class="modal-ch-fallback">${initial}</div>`;

    row.innerHTML = `
      <div class="modal-channel-left">
        ${avatarHtml}
        <div class="channel-card-info">
          <div class="channel-card-name">${escapeHtml(ch.title)}</div>
          <div class="channel-card-sub">${escapeHtml(ch.handle || ch.url)}</div>
        </div>
      </div>
      <button class="btn btn-xs btn-flat btn-danger" type="button">${t.deleteTitle}</button>
    `;

    row.querySelector("button").addEventListener("click", () => removeChannelById(ch.id));
    list.appendChild(row);
  });
}

function showChannelHub() {
  pausePlayer();
  state.previewRange = null;
  $("previewBadge").classList.add("hidden");
  $("ytPlayerHost").classList.add("hidden");
  $("directVideoPlayer").classList.add("hidden");
  $("channelHub").classList.remove("hidden");
}

function closeActiveChannel() {
  state.activeChannel = null;
  state.activePlaylist = null;
  state.channelSearchQuery = "";
  $("channelSearchInput").value = "";
  $("channelSearchResetBtn").classList.add("hidden");
  $("channelDetailView").classList.add("hidden");
  $("channelCatalogView").classList.remove("hidden");
}

async function openChannel(channel) {
  state.activeChannel = channel;
  state.activePlaylist = null;
  state.channelTab = "videos";
  state.channelSearchQuery = "";
  $("channelSearchInput").value = "";
  $("channelSearchResetBtn").classList.add("hidden");
  $("activeChannelTitle").textContent = channel.title;
  $("activeChannelTitle").title = channel.title;

  $("channelCatalogView").classList.add("hidden");
  $("channelDetailView").classList.remove("hidden");
  $("playlistSubBar").classList.add("hidden");
  $("channelSearchBar").classList.remove("hidden");

  document.querySelectorAll(".hub-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === "videos");
  });
  updateSearchPlaceholder();
  await fetchChannelFeed(false, false);
}

async function fetchChannelFeed(append = false, refresh = false) {
  if (!state.activeChannel) return;
  const list = $("channelItemsList");
  const start = append ? state.channelNextStart : 1;

  if (!append) {
    state.channelItems = [];
    list.innerHTML = `<div class="hub-empty-msg">${tr().loadingList}</div>`;
  }

  try {
    let data;
    if (state.channelSearchQuery && state.channelTab !== "playlists") {
      const q = encodeURIComponent(state.channelSearchQuery);
      data = await apiFetch(
        `/api/channels/${state.activeChannel.id}/search?q=${q}&start=${start}&count=30&refresh=${refresh}`
      );
    } else {
      data = await apiFetch(
        `/api/channels/${state.activeChannel.id}/items?tab=${state.channelTab}&start=${start}&count=30&refresh=${refresh}`
      );
    }
    const newItems = data.items || [];
    state.channelItems = append ? [...state.channelItems, ...newItems] : newItems;
    state.channelNextStart = start + 30;
    state.channelHasMore = Boolean(data.has_more);
    renderChannelItems();
  } catch (err) {
    list.innerHTML = `<div class="hub-empty-msg">${escapeHtml(err.message)}</div>`;
  }
}

async function openPlaylist(playlistUrl, title, append = false, refresh = false) {
  const list = $("channelItemsList");
  const start = append ? state.playlistNextStart : 1;

  if (!append) {
    state.activePlaylist = { url: playlistUrl, title: title || tr().playlistLabel };
    state.playlistItems = [];
    state.playlistFilterText = "";
    $("playlistFilterInput").value = "";
    $("channelSearchBar").classList.add("hidden");
    $("playlistSubBar").classList.remove("hidden");
    $("activePlaylistTitle").textContent = state.activePlaylist.title;
    list.innerHTML = `<div class="hub-empty-msg">${tr().loadingList}</div>`;
  }

  try {
    const u = encodeURIComponent(playlistUrl);
    const data = await apiFetch(`/api/playlist/items?url=${u}&start=${start}&count=30&refresh=${refresh}`);
    if (data.title && !append) {
      state.activePlaylist.title = data.title;
      $("activePlaylistTitle").textContent = data.title;
    }
    const newItems = data.items || [];
    state.playlistItems = append ? [...state.playlistItems, ...newItems] : newItems;
    state.playlistNextStart = start + 30;
    state.playlistHasMore = Boolean(data.has_more);
    renderChannelItems();
  } catch (err) {
    list.innerHTML = `<div class="hub-empty-msg">${escapeHtml(err.message)}</div>`;
  }
}

function renderChannelItems() {
  if (!state.activeChannel && !state.activePlaylist) return;
  const t = tr();
  const list = $("channelItemsList");
  list.innerHTML = "";

  if (state.activePlaylist) {
    const filter = state.playlistFilterText.trim().toLowerCase();
    const filtered = filter
      ? state.playlistItems.filter((it) => it.title.toLowerCase().includes(filter))
      : state.playlistItems;

    if (!filtered.length) {
      list.innerHTML = `<div class="hub-empty-msg">${t.emptyChannelList}</div>`;
    } else {
      filtered.forEach((v) => list.appendChild(createVideoItemRow(v)));
    }

    if (state.playlistHasMore && !filter) {
      list.appendChild(createLoadMoreRow(() => openPlaylist(state.activePlaylist.url, state.activePlaylist.title, true, false)));
    }
    return;
  }

  if (state.channelTab === "playlists") {
    const q = state.channelSearchQuery.trim().toLowerCase();
    const filtered = q
      ? state.channelItems.filter((p) => p.title.toLowerCase().includes(q))
      : state.channelItems;

    if (!filtered.length) {
      list.innerHTML = `<div class="hub-empty-msg">${t.emptyChannelList}</div>`;
    } else {
      filtered.forEach((pl) => {
        const row = document.createElement("div");
        row.className = "hub-item-row";
        const thumb = pl.thumbnail
          ? `<img class="hub-thumb" src="${escapeHtml(pl.thumbnail)}" alt="" />`
          : `<div class="hub-thumb"></div>`;
        const countTxt = pl.count ? `<span>${pl.count}</span>` : "";

        row.innerHTML = `
          ${thumb}
          <div class="hub-item-info">
            <div class="hub-item-title">${escapeHtml(pl.title)}</div>
            <div class="hub-item-meta">
              <span>${t.playlistLabel}</span>
              ${countTxt}
            </div>
          </div>
        `;
        row.addEventListener("click", () => openPlaylist(pl.url, pl.title, false, false));
        list.appendChild(row);
      });
    }
    return;
  }

  if (!state.channelItems.length) {
    list.innerHTML = `<div class="hub-empty-msg">${t.emptyChannelList}</div>`;
  } else {
    state.channelItems.forEach((v) => list.appendChild(createVideoItemRow(v)));
  }

  if (state.channelHasMore) {
    list.appendChild(createLoadMoreRow(() => fetchChannelFeed(true, false)));
  }
}

function createVideoItemRow(v) {
  const row = document.createElement("div");
  row.className = "hub-item-row";
  const thumb = v.thumbnail
    ? `<img class="hub-thumb" src="${escapeHtml(v.thumbnail)}" alt="" loading="lazy" />`
    : `<div class="hub-thumb"></div>`;
  const durTxt = v.duration_str ? `<span class="mono">${escapeHtml(v.duration_str)}</span>` : "";
  const viewsTxt = formatViews(v.view_count);

  row.innerHTML = `
    ${thumb}
    <div class="hub-item-info">
      <div class="hub-item-title">${escapeHtml(v.title)}</div>
      <div class="hub-item-meta">
        ${durTxt}
        ${durTxt && viewsTxt ? "<span>·</span>" : ""}
        <span>${escapeHtml(viewsTxt)}</span>
      </div>
    </div>
  `;

  row.addEventListener("click", () => {
    $("urlInput").value = v.url;
    analyzeUrl();
  });
  return row;
}

function createLoadMoreRow(onClick) {
  const wrap = document.createElement("div");
  wrap.className = "hub-load-more";
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "btn btn-xs btn-flat";
  btn.textContent = tr().loadMoreBtn;
  btn.addEventListener("click", () => {
    btn.disabled = true;
    btn.textContent = tr().loadingList;
    onClick();
  });
  wrap.appendChild(btn);
  return wrap;
}

// ---------------- Настройки, модалка, обновление yt-dlp ----------------

function renderFfmpegBadge() {
  if (!state.ffmpegStatus) return;
  const t = tr();
  const badge = $("ffmpegBadge");
  const icon = $("ffmpegIcon");
  const badgeText = $("ffmpegBadgeText");
  if (state.ffmpegStatus.available) {
    badge.className = "ffmpeg-status ok";
    icon.innerHTML =
      '<svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor"><path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm-1.1 14.2-4-4 1.4-1.4 2.6 2.6 5.6-5.6 1.4 1.4z"/></svg>';
    badgeText.textContent = t.ffmpegOk;
    badge.title = state.ffmpegStatus.ffmpeg_path;
  } else {
    badge.className = "ffmpeg-status err";
    icon.innerHTML =
      '<svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor"><path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm3.5 12.1-1.4 1.4L12 13.4l-2.1 2.1-1.4-1.4 2.1-2.1-2.1-2.1 1.4-1.4 2.1 2.1 2.1-2.1 1.4 1.4-2.1 2.1z"/></svg>';
    badgeText.textContent = t.ffmpegMissing;
    badge.title = t.ffmpegMissingTitle;
  }
}

async function loadSettings() {
  try {
    const data = await apiFetch("/api/settings");
    state.settings = data.config;
    state.ffmpegStatus = data.ffmpeg;
    state.defaultDownloadDir = data.default_download_dir || "";
    state.ytdlpVersion = data.ytdlp_version || "";

    $("downloadDirInput").value = data.config.download_dir || "";
    $("ffmpegDirInput").value = data.config.ffmpeg_dir || "";
    $("maxWorkersSelect").value = String(data.config.max_workers || 2);
    $("languageSelect").value = data.config.language || "ru";
    $("themeSelect").value = data.config.theme || "steel";
    $("organizeFoldersCheck").checked = data.config.organize_by_folders !== false;
    $("ytdlpVersionLabel").textContent = state.ytdlpVersion || "—";

    applyTheme(data.config.theme || "steel");
    applyLanguage(data.config.language || "ru");
  } catch (err) {
    showNotice(err.message, "error");
  }
}

function switchModalTab(tabName) {
  document.querySelectorAll(".modal-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.mtab === tabName);
  });
  $("modalTabGeneral").classList.toggle("hidden", tabName !== "general");
  $("modalTabChannels").classList.toggle("hidden", tabName !== "channels");
}

function openSettingsModal(tabName = "general") {
  if (state.settings) {
    $("downloadDirInput").value = state.settings.download_dir || "";
    $("ffmpegDirInput").value = state.settings.ffmpeg_dir || "";
    $("maxWorkersSelect").value = String(state.settings.max_workers || 2);
    $("languageSelect").value = state.settings.language || state.lang;
    $("themeSelect").value = state.settings.theme || state.theme;
    $("organizeFoldersCheck").checked = state.settings.organize_by_folders !== false;
    $("ytdlpVersionLabel").textContent = state.ytdlpVersion || "—";
  }
  switchModalTab(tabName);
  renderModalChannelsList();
  $("settingsModal").classList.remove("hidden");
}

function closeSettingsModal(revert = true) {
  $("settingsModal").classList.add("hidden");
  if (revert && state.settings) {
    applyTheme(state.settings.theme || "steel");
    applyLanguage(state.settings.language || "ru");
    $("organizeFoldersCheck").checked = state.settings.organize_by_folders !== false;
    updateClipNamePlaceholder();
  }
}

async function saveSettings() {
  try {
    const payload = {
      download_dir: $("downloadDirInput").value.trim(),
      ffmpeg_dir: $("ffmpegDirInput").value.trim(),
      max_workers: Number($("maxWorkersSelect").value),
      language: $("languageSelect").value,
      theme: $("themeSelect").value,
      organize_by_folders: $("organizeFoldersCheck").checked,
    };
    const data = await apiFetch("/api/settings", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    state.settings = data.config;
    state.ffmpegStatus = data.ffmpeg;
    closeSettingsModal(false);
    await loadSettings();
    showNotice(tr().notices.saved, "info");
  } catch (err) {
    showNotice(err.message, "error");
  }
}

async function handleUpdateYtdlp() {
  const t = tr();
  const btn = $("updateYtdlpBtn");
  btn.disabled = true;
  btn.textContent = t.updatingYtdlpBtn;
  try {
    const res = await apiFetch("/api/update-ytdlp", { method: "POST" });
    state.ytdlpVersion = res.new_version;
    $("ytdlpVersionLabel").textContent = res.new_version;
    showNotice(
      res.updated ? t.notices.ytdlpUpdated(res.new_version) : t.notices.ytdlpLatest(res.new_version),
      "info"
    );
  } catch (err) {
    showNotice(err.message, "error");
  } finally {
    btn.disabled = false;
    btn.textContent = tr().updateYtdlpBtn;
  }
}

// ---------------- Плеер предпросмотра ----------------

function ensureYouTubeApiScript() {
  if (window.YT && window.YT.Player) {
    state.ytApiReady = true;
    return;
  }
  if (document.getElementById("yt-iframe-api-script")) return;
  const tag = document.createElement("script");
  tag.id = "yt-iframe-api-script";
  tag.src = "https://www.youtube.com/iframe_api";
  document.head.appendChild(tag);
}

window.onYouTubeIframeAPIReady = function () {
  state.ytApiReady = true;
  if (state.videoInfo && state.playerMode === "yt" && $("channelHub").classList.contains("hidden")) {
    initOrLoadYtPlayer(state.videoInfo.video_id);
  }
};

function initOrLoadYtPlayer(videoId) {
  if (!videoId) return;
  $("channelHub").classList.add("hidden");
  $("directVideoPlayer").classList.add("hidden");
  $("ytPlayerHost").classList.remove("hidden");
  $("switchPlayerModeBtn").textContent = "YouTube IFrame";

  if (!state.ytApiReady) {
    ensureYouTubeApiScript();
    return;
  }

  if (state.ytPlayer && state.ytPlayerReady) {
    state.ytPlayer.cueVideoById(videoId);
    return;
  }

  $("ytPlayerHost").innerHTML = '<div id="ytInnerPlayer"></div>';
  state.ytPlayer = new YT.Player("ytInnerPlayer", {
    videoId,
    playerVars: {
      rel: 0,
      modestbranding: 1,
      origin: window.location.origin,
    },
    events: {
      onReady: () => {
        state.ytPlayerReady = true;
      },
      onError: (event) => {
        if ([101, 150, 153, 5].includes(event.data)) {
          showNotice(tr().notices.embedBlocked(event.data), "warn");
          switchToDirectStreamPlayer();
        }
      },
    },
  });
}

async function switchToDirectStreamPlayer() {
  if (!state.videoInfo) return;
  state.playerMode = "direct";
  $("switchPlayerModeBtn").textContent = tr().directStream;

  try {
    if (state.ytPlayer && state.ytPlayerReady && typeof state.ytPlayer.pauseVideo === "function") {
      state.ytPlayer.pauseVideo();
    }
  } catch (_) {}

  $("ytPlayerHost").classList.add("hidden");
  $("channelHub").classList.add("hidden");
  const videoEl = $("directVideoPlayer");
  videoEl.classList.remove("hidden");

  if (state.directStreamLoadedFor !== state.videoInfo.webpage_url) {
    try {
      const data = await apiFetch("/api/direct-stream", {
        method: "POST",
        body: JSON.stringify({ url: state.videoInfo.webpage_url }),
      });
      videoEl.src = data.stream_url;
      state.directStreamLoadedFor = state.videoInfo.webpage_url;
    } catch (err) {
      showNotice(err.message, "error");
    }
  }
}

function switchToYtPlayer() {
  if (!state.videoInfo) return;
  state.playerMode = "yt";
  $("directVideoPlayer").pause();
  initOrLoadYtPlayer(state.videoInfo.video_id);
}

function getPlayerCurrentSec() {
  if (state.playerMode === "direct") {
    return $("directVideoPlayer").currentTime || 0;
  }
  if (state.ytPlayer && state.ytPlayerReady && typeof state.ytPlayer.getCurrentTime === "function") {
    return state.ytPlayer.getCurrentTime() || 0;
  }
  return 0;
}

function seekAndPlayPlayer(sec) {
  if ($("channelHub").classList.contains("hidden") === false && state.videoInfo) {
    if (state.playerMode === "direct") switchToDirectStreamPlayer();
    else initOrLoadYtPlayer(state.videoInfo.video_id);
  }
  if (state.playerMode === "direct") {
    const v = $("directVideoPlayer");
    v.currentTime = sec;
    v.play().catch(() => {});
    return;
  }
  if (state.ytPlayer && state.ytPlayerReady) {
    state.ytPlayer.seekTo(sec, true);
    state.ytPlayer.playVideo();
  }
}

function pausePlayer() {
  try {
    if (state.playerMode === "direct") {
      $("directVideoPlayer").pause();
      return;
    }
    if (state.ytPlayer && state.ytPlayerReady && typeof state.ytPlayer.pauseVideo === "function") {
      state.ytPlayer.pauseVideo();
    }
  } catch (_) {}
}

function togglePlayPause() {
  if (!state.videoInfo || !$("channelHub").classList.contains("hidden")) return;
  if (state.playerMode === "direct") {
    const v = $("directVideoPlayer");
    if (v.paused) v.play().catch(() => {});
    else v.pause();
    return;
  }
  if (state.ytPlayer && state.ytPlayerReady && window.YT) {
    const st = state.ytPlayer.getPlayerState();
    if (st === YT.PlayerState.PLAYING) state.ytPlayer.pauseVideo();
    else state.ytPlayer.playVideo();
  }
}

function previewClipRange(startSec, endSec, label) {
  state.previewRange = { start: startSec, end: endSec, label };
  const badge = $("previewBadge");
  badge.textContent = `${formatTimecode(startSec)} – ${formatTimecode(endSec)}`;
  badge.classList.remove("hidden");
  seekAndPlayPlayer(startSec);
}

setInterval(() => {
  if (!state.videoInfo) return;
  const cur = getPlayerCurrentSec();
  $("playerCurrentTime").textContent = formatTimecode(cur);

  if (state.previewRange && cur >= state.previewRange.end) {
    pausePlayer();
    state.previewRange = null;
    $("previewBadge").classList.add("hidden");
  }
}, 150);

// ---------------- Анализ видео и прогноз ----------------

function getSelectedQualityOption() {
  if (!state.videoInfo) return null;
  const qId = $("qualitySelect").value;
  return state.videoInfo.quality_options.find((q) => q.id === qId) || state.videoInfo.quality_options[0];
}

function computeEstimateLocal(clipDurSec, totalDurSec, qOpt, accurateCut) {
  if (!qOpt) return { humanSize: "—", estMb: 0, estTimeSec: 0 };
  const dur = Math.max(0.5, clipDurSec);
  const qId = qOpt.id;
  const avgSpeed = Number(state.settings?.last_avg_speed_mbps || 8.0);
  const fallbackKbps = {
    "2160p": 35000, "1440p": 18000, "1080p60": 10500, "1080p": 6000,
    "720p": 3200, "480p": 1500, "360p": 800, audio_mp3: 192, audio_m4a: 130,
  };

  let estBytes = 0;
  let note = "VBR ±15%";

  if (qId === "audio_mp3") {
    estBytes = ((192 * 1000) / 8) * dur;
    note = "CBR 192k";
  } else if (qOpt.total_bytes > 0 && totalDurSec > 0) {
    estBytes = qOpt.total_bytes * Math.min(1, dur / totalDurSec);
    note = "VBR ±10–15%";
  } else if (qOpt.total_kbps > 0) {
    estBytes = ((qOpt.total_kbps * 1000) / 8) * dur;
  } else {
    const kbps = fallbackKbps[qId] || 5000;
    estBytes = ((kbps * 1000) / 8) * dur;
    note = "±25%";
  }

  const estMb = estBytes / (1024 * 1024);
  const dlSec = estMb / Math.max(0.5, avgSpeed);
  let overhead = 2;
  if (accurateCut && !qOpt.is_audio) {
    const factor = qOpt.height >= 2160 ? 0.65 : qOpt.height >= 1080 ? 0.35 : 0.2;
    overhead += dur * factor;
  }

  return {
    estBytes: Math.round(estBytes),
    estMb,
    humanSize: `~${formatBytes(estBytes)} (${note})`,
    estTimeSec: Math.max(1, Math.round(dlSec + overhead)),
  };
}

function updateLiveEstimate() {
  const qOpt = getSelectedQualityOption();
  if (!state.videoInfo || !qOpt) {
    $("estClipDur").textContent = "00:00:00";
    $("estClipSize").textContent = "—";
    $("estClipTime").textContent = "—";
    $("fullVideoEstLabel").textContent = "";
    return;
  }

  const startSec = parseTimecode($("startInput").value);
  const endSec = parseTimecode($("endInput").value);

  if (startSec !== null && endSec !== null && endSec > startSec) {
    const dur = endSec - startSec;
    const est = computeEstimateLocal(dur, state.videoInfo.duration, qOpt, state.accurateCut);
    $("estClipDur").textContent = formatTimecode(dur);
    $("estClipSize").textContent = est.humanSize;
    $("estClipTime").textContent = `~${formatEta(est.estTimeSec)}`;
  } else {
    $("estClipDur").textContent = tr().intervalErr;
    $("estClipSize").textContent = "—";
    $("estClipTime").textContent = "—";
  }

  const fullEst = computeEstimateLocal(
    state.videoInfo.duration || 60,
    state.videoInfo.duration || 60,
    qOpt,
    false
  );
  $("fullVideoEstLabel").textContent = `(${formatBytes(fullEst.estBytes)})`;
}

async function analyzeUrl() {
  const t = tr();
  const url = $("urlInput").value.trim();
  if (!url) {
    showNotice(t.notices.enterUrl, "warn");
    return;
  }

  $("analyzeBtn").disabled = true;
  $("analyzeBtnText").textContent = t.loadingBtn;
  showNotice(t.notices.analyzing, "info");

  try {
    const info = await apiFetch("/api/analyze", {
      method: "POST",
      body: JSON.stringify({ url }),
    });

    state.videoInfo = info;
    state.directStreamLoadedFor = null;
    state.previewRange = null;
    $("previewBadge").classList.add("hidden");
    $("openChannelsViewBtn").classList.remove("hidden");

    $("videoMetaLine").classList.remove("hidden");
    $("videoTitle").textContent = info.title;
    $("videoTitle").title = info.title;
    $("videoDuration").textContent = info.duration_str;

    const qSelect = $("qualitySelect");
    qSelect.innerHTML = "";
    info.quality_options.forEach((opt) => {
      const el = document.createElement("option");
      el.value = opt.id;
      el.textContent = translateQualityLabel(opt);
      qSelect.appendChild(el);
    });
    qSelect.disabled = false;

    $("startInput").value = "00:00:00";
    $("endInput").value = formatTimecode(Math.min(30, info.duration || 30));

    $("captureStartBtn").disabled = false;
    $("captureEndBtn").disabled = false;
    $("addClipBtn").disabled = false;
    $("downloadFullBtn").disabled = false;
    $("switchPlayerModeBtn").disabled = false;

    state.playerMode = "yt";
    initOrLoadYtPlayer(info.video_id);
    updateLiveEstimate();
    showNotice("");
  } catch (err) {
    showNotice(err.message, "error");
  } finally {
    $("analyzeBtn").disabled = false;
    $("analyzeBtnText").textContent = tr().loadBtn;
  }
}

// ---------------- Менеджер фрагментов ----------------

function addClipToList() {
  if (!state.videoInfo) return;
  const t = tr();
  const startSec = parseTimecode($("startInput").value);
  const endSec = parseTimecode($("endInput").value);

  if (startSec === null || endSec === null) {
    showNotice(t.notices.badTimecodes, "warn");
    return;
  }
  if (endSec <= startSec) {
    showNotice(t.notices.endBeforeStart, "warn");
    return;
  }
  if (state.videoInfo.duration > 0 && endSec > state.videoInfo.duration + 1) {
    showNotice(t.notices.exceedsDur, "warn");
    return;
  }

  const qOpt = getSelectedQualityOption();
  const customName = $("clipNameInput").value.trim();
  const tcPair = `${formatTimecode(startSec).replace(/:/g, "-")}_${formatTimecode(endSec).replace(/:/g, "-")}`;
  const organize = state.settings ? state.settings.organize_by_folders !== false : true;
  const autoName = organize ? tcPair : `${state.videoInfo.title.slice(0, 45)} [${tcPair}]`;

  const clip = {
    id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now() + Math.random()),
    selected: true,
    url: state.videoInfo.webpage_url,
    video_title: state.videoInfo.title,
    channel_name: state.videoInfo.uploader || (state.activeChannel && state.activeChannel.title) || "YouTube",
    total_duration: state.videoInfo.duration,
    start_sec: startSec,
    end_sec: endSec,
    start_str: formatTimecode(startSec),
    end_str: formatTimecode(endSec),
    filename: customName || autoName,
    quality_option: qOpt,
    accurate_cut: state.accurateCut,
  };

  state.clips.push(clip);
  $("clipNameInput").value = "";
  showNotice("");
  renderClipsList();
}

function renderClipsList() {
  const t = tr();
  const container = $("clipsList");
  $("clipsCountBadge").textContent = String(state.clips.length);

  if (state.clips.length === 0) {
    container.innerHTML = `<div class="empty-row">${t.clipsEmptyRow}</div>`;
    $("clipsSummaryText").textContent = t.clipsSubEmpty;
    $("toggleSelectAllBtn").disabled = true;
    $("downloadSelectedBtn").disabled = true;
    $("downloadSelectedBtn").textContent = t.selectedBtn(0);
    $("downloadAllClipsBtn").disabled = true;
    return;
  }

  $("toggleSelectAllBtn").disabled = false;
  $("downloadAllClipsBtn").disabled = false;

  let selectedCount = 0;
  let totalEstBytes = 0;
  let totalEstSec = 0;

  container.innerHTML = "";
  state.clips.forEach((clip) => {
    const dur = clip.end_sec - clip.start_sec;
    const est = computeEstimateLocal(dur, clip.total_duration, clip.quality_option, clip.accurate_cut);

    if (clip.selected) {
      selectedCount++;
      totalEstBytes += est.estBytes;
      totalEstSec += est.estTimeSec;
    }

    const row = document.createElement("div");
    row.className = "flat-row";
    row.innerHTML = `
      <div class="row-top">
        <div class="row-title-wrap">
          <input type="checkbox" class="clip-check" ${clip.selected ? "checked" : ""} />
          <span class="row-title" title="${escapeHtml(clip.filename)}">${escapeHtml(clip.filename)}</span>
        </div>
        <div class="row-actions">
          <button class="btn btn-xs btn-flat btn-preview" type="button" title="${t.previewTitle}">▶</button>
          <button class="btn btn-xs btn-accent btn-dl-one" type="button" title="${t.downloadTitle}">⬇</button>
          <button class="btn btn-xs btn-flat btn-danger btn-del" type="button" title="${t.deleteTitle}">✕</button>
        </div>
      </div>
      <div class="row-meta">
        <span class="mono">${clip.start_str} → ${clip.end_str} (${formatTimecode(dur)})</span>
        <span>·</span>
        <span>${escapeHtml(translateQualityLabel(clip.quality_option))}</span>
        <span>·</span>
        <span>${clip.accurate_cut ? t.modeAccTag : t.modeFastTag}</span>
        <span>·</span>
        <span>${est.humanSize} (~${formatEta(est.estTimeSec)})</span>
      </div>
    `;

    row.querySelector(".clip-check").addEventListener("change", (e) => {
      clip.selected = e.target.checked;
      renderClipsList();
    });

    row.querySelector(".btn-preview").addEventListener("click", () => {
      if (!state.videoInfo || state.videoInfo.webpage_url !== clip.url) {
        showNotice(t.notices.previewWrongVideo, "warn");
        return;
      }
      previewClipRange(clip.start_sec, clip.end_sec, clip.filename);
    });

    row.querySelector(".btn-dl-one").addEventListener("click", () => enqueueClips([clip]));
    row.querySelector(".btn-del").addEventListener("click", () => {
      state.clips = state.clips.filter((c) => c.id !== clip.id);
      renderClipsList();
    });

    container.appendChild(row);
  });

  $("downloadSelectedBtn").disabled = selectedCount === 0;
  $("downloadSelectedBtn").textContent = t.selectedBtn(selectedCount);

  const workers = Number(state.settings?.max_workers || 2);
  const parallelEta = Math.max(1, Math.round(totalEstSec / Math.min(workers, Math.max(1, selectedCount))));
  $("clipsSummaryText").textContent =
    selectedCount > 0
      ? t.clipsSummary(selectedCount, formatBytes(totalEstBytes), formatEta(parallelEta))
      : t.clipsSubNone;
}

// ---------------- Очередь загрузок и WebSocket ----------------

async function enqueueClips(clipsArray) {
  if (!clipsArray.length) return;
  try {
    const items = clipsArray.map((c) => ({
      url: c.url,
      video_title: c.video_title,
      channel_name: c.channel_name || "YouTube",
      mode: "clip",
      start_sec: c.start_sec,
      end_sec: c.end_sec,
      total_duration: c.total_duration,
      quality_option: c.quality_option,
      accurate_cut: c.accurate_cut,
      filename: c.filename,
    }));
    const res = await apiFetch("/api/queue/enqueue", {
      method: "POST",
      body: JSON.stringify({ items }),
    });
    renderQueue(res.snapshot);
  } catch (err) {
    showNotice(err.message, "error");
  }
}

async function enqueueFullVideo() {
  if (!state.videoInfo) return;
  const qOpt = getSelectedQualityOption();
  try {
    const res = await apiFetch("/api/queue/enqueue", {
      method: "POST",
      body: JSON.stringify({
        items: [
          {
            url: state.videoInfo.webpage_url,
            video_title: state.videoInfo.title,
            channel_name: state.videoInfo.uploader || (state.activeChannel && state.activeChannel.title) || "YouTube",
            mode: "full",
            start_sec: 0,
            end_sec: state.videoInfo.duration || 0,
            total_duration: state.videoInfo.duration || 0,
            quality_option: qOpt,
            accurate_cut: false,
            filename: state.videoInfo.title,
          },
        ],
      }),
    });
    renderQueue(res.snapshot);
  } catch (err) {
    showNotice(err.message, "error");
  }
}

const STATUS_CLASS = {
  queued: "st-queued",
  downloading: "st-downloading",
  processing: "st-processing",
  completed: "st-completed",
  cancelled: "st-cancelled",
  error: "st-error",
};

function renderQueue(snapshot) {
  if (!snapshot) return;
  state.queueSnapshot = snapshot;

  const t = tr();
  const { tasks, summary } = snapshot;
  const container = $("queueList");
  const overallBar = $("overallQueueBar");

  if (summary.active_count > 0) {
    overallBar.classList.remove("hidden");
    $("overallStatusLabel").textContent = t.overallStatus(summary.running_count, summary.max_workers, summary.active_count);
    $("overallMetricsLabel").textContent = `${summary.overall_progress.toFixed(1)}% · ${summary.total_speed_mbps.toFixed(2)} ${t.units.mbps} · ETA ${formatEta(summary.overall_eta_sec)}`;
    $("overallProgressFill").style.width = `${summary.overall_progress}%`;
    $("queueSummaryText").textContent = t.queueActive(summary.active_count);
  } else {
    overallBar.classList.add("hidden");
    $("queueSummaryText").textContent = tasks.length ? t.queueTotal(tasks.length) : t.queueIdle;
  }

  if (!tasks.length) {
    container.innerHTML = `<div class="empty-row">${t.queueEmptyRow}</div>`;
    return;
  }

  container.innerHTML = "";
  [...tasks].reverse().forEach((task) => {
    const stCls = STATUS_CLASS[task.status] || "st-queued";
    const stText = t.statuses[task.status] || t.statuses.queued;
    const isActive = ["queued", "downloading", "processing"].includes(task.status);
    const fillClass = task.status === "completed" ? "done" : task.status === "error" ? "error" : "";

    const rangeLabel = task.mode === "full" ? t.fullTag : `${task.start_str}–${task.end_str}`;
    const speedTxt = task.speed_mbps > 0 ? `${task.speed_mbps.toFixed(2)} ${t.units.mbps}` : "—";
    const sizeTxt = `${formatBytes(task.downloaded_bytes)} / ~${formatBytes(task.total_bytes_est)}`;
    const etaTxt = task.status === "completed" ? t.doneWord : formatEta(task.eta_sec);
    const qLbl = t.qLabels[task.quality_id] || task.quality_label;

    const row = document.createElement("div");
    row.className = "flat-row";
    row.innerHTML = `
      <div class="row-top">
        <div class="row-title-wrap">
          <span class="st-label ${stCls}">${stText}</span>
          <span class="row-title" title="${escapeHtml(task.filename)}">${escapeHtml(task.filename)}</span>
        </div>
        <div class="row-actions">
          ${
            isActive
              ? `<button class="btn btn-xs btn-flat btn-danger btn-cancel" type="button">${t.cancel}</button>`
              : `<button class="btn btn-xs btn-flat btn-open-folder" type="button">${t.folderBtn}</button>
                 <button class="btn btn-xs btn-flat btn-remove-task" type="button" title="${t.removeTitle}">✕</button>`
          }
        </div>
      </div>

      <div class="progress-track">
        <div class="progress-fill ${fillClass}" style="width: ${task.progress}%"></div>
      </div>

      <div class="row-meta mono">
        <span>${task.progress.toFixed(1)}%</span>
        <span>·</span>
        <span>${speedTxt}</span>
        <span>·</span>
        <span>${sizeTxt}</span>
        <span>·</span>
        <span>ETA: ${etaTxt}</span>
        <span>·</span>
        <span>${escapeHtml(rangeLabel)} (${escapeHtml(qLbl)})</span>
      </div>
      ${task.error_message ? `<div class="task-error-msg">${escapeHtml(task.error_message)}</div>` : ""}
    `;

    const cancelBtn = row.querySelector(".btn-cancel");
    if (cancelBtn) {
      cancelBtn.addEventListener("click", async () => {
        await apiFetch(`/api/queue/cancel/${task.id}`, { method: "POST" }).catch((e) => showNotice(e.message, "error"));
      });
    }

    const openBtn = row.querySelector(".btn-open-folder");
    if (openBtn) {
      openBtn.addEventListener("click", async () => {
        await apiFetch("/api/open-folder", {
          method: "POST",
          body: JSON.stringify({ file_path: task.output_path, folder_path: task.output_dir }),
        }).catch((e) => showNotice(e.message, "error"));
      });
    }

    const remBtn = row.querySelector(".btn-remove-task");
    if (remBtn) {
      remBtn.addEventListener("click", async () => {
        await apiFetch(`/api/queue/${task.id}`, { method: "DELETE" }).catch(() => {});
      });
    }

    container.appendChild(row);
  });
}

function connectWebSocket() {
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  const ws = new WebSocket(`${proto}//${location.host}/ws/progress`);
  state.ws = ws;

  ws.onmessage = (event) => {
    try {
      const snapshot = JSON.parse(event.data);
      renderQueue(snapshot);
    } catch (_) {}
  };

  ws.onclose = () => {
    setTimeout(connectWebSocket, 2000);
  };
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function updateCutHintText() {
  const t = tr();
  const hint = $("cutModeHint");
  if (state.accurateCut) {
    hint.textContent = t.accurateHint;
    hint.classList.add("warn");
  } else {
    hint.textContent = t.fastHint;
    hint.classList.remove("warn");
  }
}

function bindEvents() {
  $("toggleSettingsBtn").addEventListener("click", () => openSettingsModal("general"));
  $("ffmpegBadge").addEventListener("click", () => openSettingsModal("general"));
  $("closeSettingsBtn").addEventListener("click", () => closeSettingsModal(true));
  $("cancelSettingsBtn").addEventListener("click", () => closeSettingsModal(true));
  $("saveSettingsBtn").addEventListener("click", saveSettings);
  $("updateYtdlpBtn").addEventListener("click", handleUpdateYtdlp);

  $("useAppDirBtn").addEventListener("click", () => {
    if (state.defaultDownloadDir) {
      $("downloadDirInput").value = state.defaultDownloadDir;
    }
  });
  $("organizeFoldersCheck").addEventListener("change", updateClipNamePlaceholder);

  document.querySelectorAll(".modal-tab").forEach((btn) => {
    btn.addEventListener("click", () => switchModalTab(btn.dataset.mtab));
  });

  $("settingsModal").addEventListener("click", (e) => {
    if (e.target === $("settingsModal")) closeSettingsModal(true);
  });

  $("themeSelect").addEventListener("change", (e) => applyTheme(e.target.value));
  $("languageSelect").addEventListener("change", (e) => applyLanguage(e.target.value));

  $("hubAddChannelBtn").addEventListener("click", () => addChannelFromInput($("hubAddChannelInput"), $("hubAddChannelBtn")));
  $("hubAddChannelInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") addChannelFromInput($("hubAddChannelInput"), $("hubAddChannelBtn"));
  });

  $("modalAddChannelBtn").addEventListener("click", () => addChannelFromInput($("modalAddChannelInput"), $("modalAddChannelBtn")));
  $("modalAddChannelInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") addChannelFromInput($("modalAddChannelInput"), $("modalAddChannelBtn"));
  });

  $("backToChannelsBtn").addEventListener("click", closeActiveChannel);
  $("openChannelsViewBtn").addEventListener("click", showChannelHub);

  document.querySelectorAll(".hub-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!state.activeChannel) return;
      state.channelTab = btn.dataset.tab;
      state.activePlaylist = null;
      state.channelSearchQuery = "";
      $("channelSearchInput").value = "";
      $("channelSearchResetBtn").classList.add("hidden");
      $("playlistSubBar").classList.add("hidden");
      $("channelSearchBar").classList.remove("hidden");
      document.querySelectorAll(".hub-tab").forEach((b) => b.classList.toggle("active", b === btn));
      updateSearchPlaceholder();
      fetchChannelFeed(false, false);
    });
  });

  const runChannelSearch = () => {
    const q = $("channelSearchInput").value.trim();
    if (state.channelTab === "playlists" && q.includes("list=")) {
      openPlaylist(q, tr().playlistLabel, false, false);
      return;
    }
    state.channelSearchQuery = q;
    $("channelSearchResetBtn").classList.toggle("hidden", !q);
    if (state.channelTab === "playlists") {
      renderChannelItems();
    } else {
      fetchChannelFeed(false, false);
    }
  };

  $("channelSearchBtn").addEventListener("click", runChannelSearch);
  $("channelSearchInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") runChannelSearch();
  });
  $("channelSearchInput").addEventListener("input", () => {
    if (state.channelTab === "playlists") {
      state.channelSearchQuery = $("channelSearchInput").value;
      $("channelSearchResetBtn").classList.toggle("hidden", !state.channelSearchQuery);
      renderChannelItems();
    }
  });

  $("channelSearchResetBtn").addEventListener("click", () => {
    state.channelSearchQuery = "";
    $("channelSearchInput").value = "";
    $("channelSearchResetBtn").classList.add("hidden");
    if (state.channelTab === "playlists") renderChannelItems();
    else fetchChannelFeed(false, false);
  });

  $("backToPlaylistsBtn").addEventListener("click", () => {
    state.activePlaylist = null;
    $("playlistSubBar").classList.add("hidden");
    $("channelSearchBar").classList.remove("hidden");
    renderChannelItems();
  });

  $("playlistFilterInput").addEventListener("input", (e) => {
    state.playlistFilterText = e.target.value;
    renderChannelItems();
  });

  $("refreshChannelBtn").addEventListener("click", () => {
    if (state.activePlaylist) {
      openPlaylist(state.activePlaylist.url, state.activePlaylist.title, false, true);
    } else {
      fetchChannelFeed(false, true);
    }
  });

  $("browseDirBtn").addEventListener("click", async () => {
    try {
      const res = await apiFetch("/api/browse-folder", { method: "POST" });
      if (res.path) {
        $("downloadDirInput").value = res.path;
        await loadSettings();
      }
    } catch (err) {
      showNotice(err.message, "warn");
    }
  });

  $("openSaveDirBtn").addEventListener("click", async () => {
    const folder = $("downloadDirInput").value.trim();
    if (!folder) return;
    await apiFetch("/api/open-folder", {
      method: "POST",
      body: JSON.stringify({ folder_path: folder }),
    }).catch((err) => showNotice(err.message, "error"));
  });

  $("pasteBtn").addEventListener("click", async () => {
    try {
      const txt = await navigator.clipboard.readText();
      if (txt) $("urlInput").value = txt.trim();
    } catch {
      showNotice(tr().notices.pasteManual, "warn");
    }
  });

  $("analyzeBtn").addEventListener("click", analyzeUrl);
  $("urlInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") analyzeUrl();
  });

  $("switchPlayerModeBtn").addEventListener("click", () => {
    if (state.playerMode === "yt") switchToDirectStreamPlayer();
    else switchToYtPlayer();
  });

  $("captureStartBtn").addEventListener("click", () => {
    $("startInput").value = formatTimecode(getPlayerCurrentSec());
    updateLiveEstimate();
  });

  $("captureEndBtn").addEventListener("click", () => {
    $("endInput").value = formatTimecode(getPlayerCurrentSec());
    updateLiveEstimate();
  });

  $("startInput").addEventListener("input", updateLiveEstimate);
  $("endInput").addEventListener("input", updateLiveEstimate);
  $("qualitySelect").addEventListener("change", updateLiveEstimate);

  const setCutMode = (accurate) => {
    state.accurateCut = accurate;
    $("modeFastBtn").classList.toggle("active", !accurate);
    $("modeAccurateBtn").classList.toggle("active", accurate);
    updateCutHintText();
    updateLiveEstimate();
  };

  $("modeFastBtn").addEventListener("click", () => setCutMode(false));
  $("modeAccurateBtn").addEventListener("click", () => setCutMode(true));

  $("addClipBtn").addEventListener("click", addClipToList);
  $("downloadFullBtn").addEventListener("click", enqueueFullVideo);

  $("toggleSelectAllBtn").addEventListener("click", () => {
    const allSelected = state.clips.every((c) => c.selected);
    state.clips.forEach((c) => (c.selected = !allSelected));
    renderClipsList();
  });

  $("downloadSelectedBtn").addEventListener("click", () => {
    enqueueClips(state.clips.filter((c) => c.selected));
  });

  $("downloadAllClipsBtn").addEventListener("click", () => {
    enqueueClips(state.clips);
  });

  $("clearFinishedBtn").addEventListener("click", async () => {
    await apiFetch("/api/queue/clear", { method: "POST" }).catch(() => {});
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !$("settingsModal").classList.contains("hidden")) {
      closeSettingsModal(true);
      return;
    }

    const tag = (e.target && e.target.tagName) || "";
    if (["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
    if (!state.videoInfo) return;

    if (e.code === "Space") {
      e.preventDefault();
      togglePlayPause();
    } else if (e.code === "KeyI") {
      e.preventDefault();
      $("startInput").value = formatTimecode(getPlayerCurrentSec());
      updateLiveEstimate();
    } else if (e.code === "KeyO") {
      e.preventDefault();
      $("endInput").value = formatTimecode(getPlayerCurrentSec());
      updateLiveEstimate();
    } else if (e.code === "ArrowLeft") {
      e.preventDefault();
      const step = e.shiftKey ? 1 : 5;
      seekAndPlayPlayer(Math.max(0, getPlayerCurrentSec() - step));
    } else if (e.code === "ArrowRight") {
      e.preventDefault();
      const step = e.shiftKey ? 1 : 5;
      seekAndPlayPlayer(getPlayerCurrentSec() + step);
    }
  });
}

(async function init() {
  ensureYouTubeApiScript();
  bindEvents();
  await loadSettings();
  await loadChannels();
  const initialQueue = await apiFetch("/api/queue").catch(() => null);
  if (initialQueue) renderQueue(initialQueue);
  connectWebSocket();
})();