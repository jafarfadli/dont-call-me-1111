// Browser helpers for Don't Call Me! (WebGL builds only).
mergeInto(LibraryManager.library, {
  // Saves a text file through the browser's download (the playtest log, see PlaytestLog.Export;
  // Training's CSV for trainers, see PlaytestLog.SaveText).
  DCM_DownloadText: function (fileNamePtr, textPtr) {
    var fileName = UTF8ToString(fileNamePtr);
    var text = UTF8ToString(textPtr);
    var type = /\.csv$/i.test(fileName) ? "text/csv" : "application/x-ndjson";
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

  // What a Training session is doing ("call:3:Training_BankFraudDesk", "debrief:3:...", "results:..."),
  // for tools that drive the page (see TrainingDirector.State).
  DCM_SetState: function (statePtr) {
    window.dcmTraining = UTF8ToString(statePtr);
  },
});
