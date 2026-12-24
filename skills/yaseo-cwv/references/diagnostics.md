# From measurement to an actionable fix

## Establish a baseline

1. Determine whether the issue covers a page, template or wider site. With GSC access, select high-traffic examples from the same group and include a faster control URL. Ask only for information that changes the decision.
2. Record device, software version, geography, cache, cookies, experiment variant, network, consent state and user journey. Change one variable at a time. Aim for 3–5 matched runs or more when variance is high.
3. Prioritize a poor p75 affecting a critical journey. When field and lab disagree, check whether the test reproduced the same content and interaction. Nonoverlapping ranges are a useful signal but do not establish statistical significance.
4. Keep templates separate. An origin result can guide investigation when URL samples are thin. It cannot establish that a specific product page has a problem. For small sites consider a local test of representative pages and consent-aware real user monitoring.

## LCP

Verify the final significant LCP candidate in the Performance trace. Check whether a different element becomes LCP after the change. For an image in a single run, compare the HTML response, resource request start, resource response end and LCP time. A phase's share is its duration divided by the sum of all phase durations for that run. Never add p75 values across populations. For text and embedded content avoid inventing image download stages.

| Longest phase | Inspect | Small experiment | Evidence against the hypothesis |
| --- | --- | --- | --- |
| TTFB | Redirects, Server-Timing, cache HIT and MISS, HTML response | Remove a redundant redirect or time a server query on a preview | HTML arrives quickly but content appears late |
| Resource load delay | Request initiator, initial HTML, discovery through JS or CSS, lazy loading, priority | Expose the LCP image in the initial response. If lazy-loaded, remove lazy loading only there. Test priority separately | The request already starts with the HTML response or the browser chooses another image |
| Resource load duration | Network, currentSrc, rendered size, DPR, transfer size and cache status | Match size to viewport and pixel density. Correct sizes and srcset. Compare visual quality | The image arrives early but is painted late |
| Element render delay | Blocking styles, fonts, decoding, main-thread work and hidden slides | Remove a single rendering dependency on an isolated preview and record when the content appears | Moving work delays the first interaction or shifts the layout |

Verify any preload uses the browser's actual variant and avoids duplicate downloads. Avoid setting high priority on an entire gallery. Never propose shared caching of personalized responses without verifying privacy controls.

## INP

Choose a real interaction such as opening a filter, selecting a variant or typing. Verify the delay in an interaction trace. Do not sum overlapping durations within the same interaction.

- **Input delay.** Inspect main-thread tasks before the event. In isolation, move a single nonessential task or break work into smaller chunks. Repeat during loading and after it finishes.
- **Processing duration.** Inspect the call stack for synchronous filtering, repeated renders and forced layout. Measure a specific function. Test a narrower update or move expensive calculations off the main thread.
- **Presentation delay.** Check style, layout and paint costs. Reduce the number of updated elements. Verify visible feedback, keyboard behavior and performance on slower hardware.

If TBT is high and INP is good, first determine whether a long task blocks actual input. With low TBT and poor INP, reproduce later actions and longer sessions. Custom RUM requires correct page lifecycle handling and avoiding duplicate updates. Keep entered text and personal data private.

## CLS

Find the session window with the highest sum. A gap of at least 1 s or a span of at least 5 s starts a new window. Ignore entries with hadRecentInput. Inspect the frame before the shift. The recorded element may simply have been moved by content appearing above it.

- For images, videos or ads compare reserved space before and after. Define dimensions, an aspect ratio or a stable container at the required widths.
- For banners, dynamic recommendations and widgets, test delayed insertion while scrolling or changing consent. Preserve accessibility.
- For text, compare fallback and final font metrics and line counts. Vary the width and simulate slow font delivery.
- Investigate late shifts, embedded frames and content revealed by scrolling. A short main-document observer has limited coverage.

## Stack-specific checks

| Environment | Inspect | Verify |
| --- | --- | --- |
| WordPress and WooCommerce | Rendered HTML, featured image, blocks, theme scripts, duplicate lazy loading or preloads | Change one rule on a copy, clear the relevant cache and test the cart, variants and logged-out view |
| Shopify | Theme preview, first Liquid section, image CDN parameters, first gallery image, app embeds | Use the same product and variant. Check gallery, price and cart. Account for preview vs public page differences |
| Next.js and React | Installed version, initial HTML versus DOM, image props, data dependencies, hydration cost and profiler | Use a production build and version-appropriate image APIs. Verify a single resource request, consistent hydration and first click |
| Static page or SPA | Network initiator, head styles, initial content, modules and late resource discovery | Test full navigation separately from internal routing. Keep populations separate |

## Close the task

Give the URL, device, observation, hypothesis, falsification test, smallest component change, acceptance criterion and rollback condition. State baseline and measurable target. Protect at least one other metric and a user-facing function. If LCP improves while CLS worsens, investigate the regression before expanding the rollout. Confirm lab results, functional checks and the complete field window independently.

## References

[Web Vitals](https://web.dev/articles/vitals) · [LCP optimization](https://web.dev/articles/optimize-lcp) · [INP](https://web.dev/articles/inp) · [CLS](https://web.dev/articles/cls) · [Chrome DevTools Performance](https://developer.chrome.com/docs/devtools/performance/overview) · [web-vitals for RUM](https://github.com/GoogleChrome/web-vitals)
