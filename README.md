# Supper Swap · Free meal planner and grocery list

Plan three or five dinners for two, four or six people. Swap a meal, subtract what you have at home and take the remaining list shopping. No account or app installation needed.

**[Plan five dinners](https://mjphd66-alt.github.io/three-dinner-planner/planner.html?menu=week)** · [Start with three](https://mjphd66-alt.github.io/three-dinner-planner/planner.html) · [Compare pack prices](https://mjphd66-alt.github.io/three-dinner-planner/pack-calculator.html) · [Download the offline kit](https://github.com/mjphd66-alt/three-dinner-planner/releases/download/free-v1.4.0/Supper-Swap-Store.zip)

## Try a dinner swap

Open the [three-night planner](https://mjphd66-alt.github.io/three-dinner-planner/planner.html) with its original menu for four. Choose **Night 3 only** and swap tomato pasta for cheesy bean folds. Dinner now uses more tortillas, but you can skip three ingredients.

| For four people | Before | After |
| --- | ---: | ---: |
| Different grocery items with an empty pantry | 10 | 7 |
| Tortillas needed | 8 | 16 |
| Packs of 10 to buy if you already have 6 | 1 | 1 |

[Adjust the seven-item example](https://mjphd66-alt.github.io/three-dinner-planner/planner.html?menu=seven) or [print the one-page menu and list](https://mjphd66-alt.github.io/three-dinner-planner/Three-Dinners-QR.pdf). The example, three-night menu and five-night menu save separately.

## Which pack costs less?

[Try the 14-tortilla example](https://mjphd66-alt.github.io/three-dinner-planner/pack-calculator.html?example=tortillas). The 10-pack has the lower unit price, but buying one of each saves $0.70 at checkout compared with two 10-packs.

| To get at least 14 tortillas | Checkout total | Left over |
| --- | ---: | ---: |
| Three 6-packs at $1.80 | $5.40 | 4 |
| Two 10-packs at $2.50 | $5.00 | 6 |
| One of each | **$4.30** | **2** |

Use **Copy example link** on the website to share this exact comparison. Your prices, pantry and answers stay out of the link. **Copy shopping decision** copies your own result instead.

Change **Already at home** to 4. Now a single 10-pack covers dinner for $2.50. Try your own prices and quantities to see when the answer changes.

The [grocery unit price calculator](https://mjphd66-alt.github.io/three-dinner-planner/pack-calculator.html) compares the total for each size and the cheapest mix in USD before tax. Compare whole pieces, weights (oz, lb, g, kg) or volumes (mL, L, US fl oz). Select **Try lb vs oz** to see two different labels compared in the same unit.

After editing a valid comparison that requires a purchase on the web, adults can optionally report what they bought. Selecting a response sends that choice and a random code to Supper Swap on chatgpt.site. We record the UTC date. If you haven’t bought yet, return to the same tab and select **Update after shopping** to replace the pending answer. The code keeps the update and retries together. We do not send quantities or prices. If a reply is lost, you can retry in the same tab. The v1.4.0 ZIP works offline without this poll.

## Take the list shopping

1. On the phone you’ll take to the store, select **Shop this list**. Checking off an item leaves your pantry unchanged.
2. Use **Resume shopping** in the same menu and browser. If your plans change, **Start over** replaces the checklist with the updated groceries.
3. Select **Finish shopping** when done. **Clear trip** removes the checklist. **Reset menu** clears the current menu and its trip.

[How did the shopping trip go?](https://mjphd66-alt.github.io/three-dinner-planner/feedback.html) Adults can optionally answer four questions, even if they left the list at home. Only pressing **Send feedback** sends the choices and a random retry code to Supper Swap on chatgpt.site. Feedback requires internet access.

## Offline use and privacy

Extract the ZIP and open **index.html**. Keep the files together. The v1.4.0 kit includes the store checklist, both menu lengths, the calculator and the three-night PDF. GitHub counts downloads.

Menus, recipes, pantry amounts and trip progress stay in browser storage when available. Copies on different devices or in different browsers do not sync. Planning and price comparison work offline. Quantities are estimates. The planner does not check allergies or medical diets.

Adults can [report a technical issue](https://github.com/mjphd66-alt/three-dinner-planner/issues/new?template=planner.yml) or [suggest a feature](https://github.com/mjphd66-alt/three-dinner-planner/issues/new?template=suggest.yml). Your GitHub username and post will be public. Leave out personal details, screenshots, shopping lists and survey answers.

## Estimate an entire basket

Open **Estimate whole-pack costs** below the shopping list introduction. The estimate uses one size per ingredient, in recipe units. Adjust both the size and the illustrative USD price for your store. For cans, enter the usable yield after draining. For dry and cooked foods, match the form named in the recipe. The separate pack calculator can still compare two sizes.

For the original five dinners for four, 6 tortillas at home leave 14 to buy. At the example prices, two 10-packs cost $5 and leave 6. With no other pantry stock, all 12 items cost $43.50 before tax, of which $37.36 is used from the new packs. This is a worked example, and prices vary. Unknown items need a size and price before a total is available.

**Shop by pack** starts a checklist with whole packs and line totals. Changes to prices or quantities leave a saved trip intact. Use **Start over** to refresh the current type of trip. Finish and clear a pack trip to go back to the quantity list. Pack edits save separately for each menu when browser storage works.

## Try the eight-ingredient week

Open the [free price worksheet](printable.html#basket) or print the [two-page recipe PDF](eight-ingredients.pdf). This separate three-dinner sample serves four. Its pantry and checked rows stay separate from the other menus. With two pitas on hand the example comes to $21.45, including $0.60 of unused dry orzo. Start with an empty pantry to see $24.15 instead. These are example US prices before tax. The extra food has value, with no savings implied.

Enter usable quantities in the unit shown. For the sample's canned chickpeas only, the recipe uses whole 15 oz cans, so compare the labeled weight before draining. Adjust any quantities or USD prices and print, copy or save the resulting list as text. The two-page PDF keeps its original example prices.

The optional question concerns just the proposed 12-dinner paper edition (SS-4W-3N-4P-v1). No purchase is available. Saving keeps your choice in this browser. You may show or copy a short versioned summary with a fixed optional reason. Neither your groceries nor your identity appear in it. Nothing is submitted. Clear removes your saved choice here, leaving any copies you already made alone.

The original v1.4.0 release predates this estimate and printable. To use the new version offline from this branch, keep the HTML files and both free PDFs together, then open index.html. A copy of planner.html alone can plan and estimate packs.

## Run the browser checks

With Python, Playwright and Chromium installed, run `python tests/browser.py`. Set the environment variable `BROWSER_CHANNEL` to `msedge` to use installed Edge. Optional `SCREENSHOTS` names an existing output folder. The tests use disposable browser contexts, a temporary loopback server and offline files. They block external requests.
