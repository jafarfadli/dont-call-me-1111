// Browser helpers for Don't Call Me! (WebGL builds only).
mergeInto(LibraryManager.library, {
  $dcmHandOver: function (blob, fileName) {
    var link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = fileName;
    document.body.appendChild(link);
    link.click();
    setTimeout(function () {
      URL.revokeObjectURL(link.href);
      link.remove();
    }, 1000);
  },

  // Saves a picture the game drew (PictureFile).
  DCM_DownloadPicture__deps: ["$dcmHandOver"],
  DCM_DownloadPicture: function (fileNamePtr, data, length) {
    dcmHandOver(new Blob([HEAPU8.slice(data, data + length)], { type: "image/png" }), UTF8ToString(fileNamePtr));
  },

  // Saves a text file through the browser's download (the playtest log, see PlaytestLog.Export;
  // Training's CSV and the Story's JSON, see PlaytestLog.SaveText).
  DCM_DownloadText__deps: ["$dcmHandOver"],
  DCM_DownloadText: function (fileNamePtr, textPtr) {
    var fileName = UTF8ToString(fileNamePtr);
    var text = UTF8ToString(textPtr);
    var type = /\.csv$/i.test(fileName) ? "text/csv" : /\.json$/i.test(fileName) ? "application/json" : "application/x-ndjson";
    dcmHandOver(new Blob([text], { type: type }), fileName);
  },

  // A copy of the player's saves that outlives the build (Saves.cs): localStorage belongs to the site, not to the
  // build's address. Private windows may refuse it: then there is no copy.
  DCM_KeepSave: function (keyPtr, valuePtr) {
    try {
      var key = "dont-call-me/" + UTF8ToString(keyPtr);
      var value = UTF8ToString(valuePtr);
      if (value) localStorage.setItem(key, value);
      else localStorage.removeItem(key);
    } catch (e) {}
  },

  DCM_KeptSave: function (keyPtr) {
    var value = "";
    try {
      value = localStorage.getItem("dont-call-me/" + UTF8ToString(keyPtr)) || "";
    } catch (e) {}
    var size = lengthBytesUTF8(value) + 1;
    var at = _malloc(size);
    stringToUTF8(value, at, size);
    return at;
  },

  // The picture's pixels to one of the page's: two or more on a dense screen (PointerTravel.cs).
  DCM_PixelRatio: function () {
    return window.devicePixelRatio || 1;
  },

  // Full screen for the whole page (FullScreen.cs): the canvas already fills the page. In a frame it works
  // when the frame is allowed to, as itch.io's is.
  DCM_CanFullScreen: function () {
    var d = document;
    return d.fullscreenEnabled || d.webkitFullscreenEnabled ? 1 : 0;
  },

  DCM_IsFullScreen: function () {
    return document.fullscreenElement || document.webkitFullscreenElement ? 1 : 0;
  },

  // In the page's pixels: a sharp display has two or more of its own to each.
  DCM_FrameHeight: function () {
    return window.innerHeight;
  },

  DCM_SetFullScreen: function (on) {
    var d = document, page = d.documentElement;
    var full = d.fullscreenElement || d.webkitFullscreenElement;
    if (!!on === !!full) return;
    var ask = on ? page.requestFullscreen || page.webkitRequestFullscreen : d.exitFullscreen || d.webkitExitFullscreen;
    if (!ask) return;
    var asked = ask.call(on ? page : d);
    if (!asked || !asked.then) return;
    asked.then(function () {
      // Esc belongs to the game (it closes panels); where a browser allows it, holding Esc leaves instead.
      if (on && navigator.keyboard && navigator.keyboard.lock) navigator.keyboard.lock(["Escape"]).catch(function () {});
    }).catch(function () {});
  },

  // What the Story is doing ("say", "choose:2:1", "call:ask:ryu", "end"; see StoryDirector.State) and, at
  // the end, its results as JSON, for tools that drive the page.
  DCM_SetStory: function (statePtr, resultsPtr) {
    window.dcmStory = UTF8ToString(statePtr);
    var results = UTF8ToString(resultsPtr);
    if (results) window.dcmStoryResults = results;
  },

  // What a Training session is doing ("call:3:Training_BankFraudDesk", "debrief:3:...", "results:..."),
  // for tools that drive the page (see TrainingDirector.State).
  DCM_SetState: function (statePtr) {
    window.dcmTraining = UTF8ToString(statePtr);
  },
});
