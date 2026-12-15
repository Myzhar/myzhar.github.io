/* Quiz engagement: counts how many readers open "Show correct answers" in the tutorial quizzes.

   The answers are in a <details> element, which loads nothing when opened, so neither GA4 nor
   GoatCounter can see it on their own. When a reader opens one, this sends:
   - GA4: event "quiz_answers_shown", with quiz_page (the page path) and quiz_index
     (1 for the first quiz box on the page, 2 for the second, and so on);
   - GoatCounter: event "quiz/<page path>", e.g. quiz/tutorials/ros2/understanding-ros2-qos/.

   Each box counts once per page load, so opening and closing it again is not counted twice.
   Automated browsers are skipped (window.myzharIsBot, see _includes/head/custom.html).
   Nothing about the reader or their answers is sent. */
(function () {
  "use strict";

  var LABEL = "show correct answers";

  function quizBoxes() {
    var all = document.querySelectorAll("details");
    var boxes = [];
    for (var i = 0; i < all.length; i++) {
      var summary = all[i].querySelector("summary");
      if (summary && summary.textContent.trim().toLowerCase() === LABEL) boxes.push(all[i]);
    }
    return boxes;
  }

  var boxes = quizBoxes();
  if (!boxes.length || window.myzharIsBot) return;

  var path = location.pathname;

  boxes.forEach(function (box, i) {
    var counted = false;
    box.addEventListener("toggle", function () {
      if (!box.open || counted) return;
      counted = true;

      if (typeof window.gtag === "function") {
        window.gtag("event", "quiz_answers_shown", {
          quiz_page: path,
          quiz_index: i + 1
        });
      }

      if (window.goatcounter && typeof window.goatcounter.count === "function") {
        window.goatcounter.count({
          path: "quiz" + path,
          title: "Quiz answers shown: " + document.title,
          event: true
        });
      }
    });
  });
})();
