# Record the Daily Brew demo

Aim for 4 minutes 30 seconds, leaving a 30-second buffer. Open the storefront, Brew Buddy, and Benchmark in separate tabs before recording. Keep this guide off screen. The points below describe the implementation. Explain them in your own words.

**0:00–0:55 · Show the storefront.** Start on Classic. Show the ₹540 price for six 200 ml bottles and switch to Hazelnut. The photo, ingredients, price and reviews change. Open one FAQ. Explain your choice of Part A: “I wanted to show how two products share one template.” Point to the two product JSON files and the shared store.js renderer.

**0:55–1:25 · Show the offer.** During the configured offer, add two packs and show the discount in the bag. For two Classic packs the merchandise total changes from ₹1,080 to ₹918. Explain that the banner and discount use the same date check. If recording after the promotion expires, show the date config and explain the hidden banner.

**1:25–2:20 · Ask Brew Buddy.** Type “How do I make cold brew from ground coffee at home?” Point to the retrieved passage IDs, real token counts and latency. Then ask “Where is my order?” Show the direct support handoff with zero model tokens.

**2:20–3:20 · Show the benchmark.** Read the observed mean input tokens, projected cost and scores from the live results table. Explain that both versions used the same model and 15 questions. The ₹/1,000 column is an illustrative hosted-price projection. The model ran locally and API spend was ₹0.

**3:20–4:10 · Explain a mistake and its fix.** Select question 12 in Benchmark. The initial model answer incorrectly called a ₹700 basket eligible for free shipping. The written policy requires ₹750. Show the final amount-aware reply and explain the boundary tests at ₹749.99 and ₹750. The original outputs remain in eval/first-run. Describe the AI's role in finding and fixing the problem accurately.

**4:10–4:30 · Show a limitation.** Select an answer marked Miss. Compare it with the rubric and name what is missing. Explain that the next evaluation should use fresh questions and independent human grades.

Before submission, review the answers and code yourself, record the walkthrough, and share the GitHub repo and recording through the assignment's requested channel.
