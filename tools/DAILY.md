# Daily Instagram story – runbook

Goal: once a day publish ONE new story on @japanitems.archive showing one product from japan-items.com.

1. **Pick a product** (Shopify MCP, Admin GraphQL). Rotate categories by day of year:
   guitars → cameras → gaming → bags → audio → music.
   Collections: `music-electric-guitars`, `cameras`, `gaming`, `women-bags`, `audio`, `music`.
   Take an ACTIVE product with a clean photo, newest first (`sortKey: CREATED, reverse: true`).
   Skip anything already listed in `stories/posted.txt`.
2. **Get the photo**: in the built-in browser open the product's `cdn.shopify.com` image URL
   (`?width=1000`), then run JS there to read it as a data URL and save the base64 to a file.
3. **Render**: `python3 tools/make_story.py --image p.jpg --category <cat> --name "<short model name>" --out stories/<YYYY-MM-DD>/story.jpg`
   (deps: `pip install --break-system-packages "rembg[cpu]" scipy`; model isnet-general-use downloads from GitHub).
   **The photo must be perfect – owner's hard rule.** Before publishing, look at the whole story AND
   at full-resolution crops (1:1, e.g. with PIL) of every edge of the product: body outline, neck,
   headstock/ends, straps, thin parts. Reject the product (pick another, don't "fix" it) if there is
   ANY: missing or cut-off part, dark/light halo or fringe along the outline, leftover background
   (floor, table, box, hand), blur or visible upscaling, text/labels in the photo, odd shadow.
   When in doubt, reject. Prefer photos where the product clearly contrasts with its background.
   If no product in today's category passes, try the next category; if none passes at all, publish
   nothing and tell the owner.
4. **Push** to `main`, then wait ~30 s for raw.githubusercontent.com.
5. **Publish** in the built-in browser on a `developers.facebook.com` tab (tokens live in that origin's
   localStorage: `ji_page_token`, `ji_ig_id`). POST `/{ig}/media` with `media_type=STORIES` and
   `image_url=https://raw.githubusercontent.com/szymonreducha-sys/japan-items-media/main/stories/<date>/story.jpg`,
   poll `status_code` until FINISHED, then POST `/{ig}/media_publish`.
6. Append `<date> <product handle>` to `stories/posted.txt` and push.

Never print the tokens. If the Graph API returns error 190 (expired/invalid token), stop and tell the
owner to regenerate the token in Graph API Explorer (app "Japan Items Stories").
