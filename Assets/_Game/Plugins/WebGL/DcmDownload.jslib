// Browser helpers for Don't Call Me! (WebGL builds only).
mergeInto(LibraryManager.library, {
  // Saves a text file through the browser's download (the playtest log, see PlaytestLog.Export;
  // Training's CSV and the Story's JSON, see PlaytestLog.SaveText).
  DCM_DownloadText: function (fileNamePtr, textPtr) {
    var fileName = UTF8ToString(fileNamePtr);
    var text = UTF8ToString(textPtr);
    var type = /\.csv$/i.test(fileName) ? "text/csv" : /\.json$/i.test(fileName) ? "application/json" : "application/x-ndjson";
    var blob = new Blob([text], { type: type });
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
