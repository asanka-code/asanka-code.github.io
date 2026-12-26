# Adding a blog article

The blog lives at `/blog/` and works with this repository's existing static
GitHub Pages setup. The 249 migrated posts keep their original year, month,
and slug, under `/blog/YYYY/MM/slug.html`. Images are stored in
`blog/assets/images/`. No Blogger account, external image host, or site build
framework is needed to add a post.

1. Write the article body as an HTML fragment in a file outside the repo, such
   as `/tmp/article.html`. Use markup such as `<p>`, `<h2>`, and `<pre>`
   without wrapping it in `<html>` or `<body>`.
2. Put images in `blog/assets/images/` with unique names. Use references like
   `<img src="/blog/assets/images/my-figure.png" alt="Description">`.
3. Run from the site checkout (Python 3, no extra packages):

   ```sh
   python3 tools/blog.py add --title "My new article" --date YYYY-MM-DD --body /tmp/article.html
   ```

   The command creates the dated post, adds it to `blog/posts.json`, and
   refreshes the landing page and sitemap. Use `--slug` to choose a permanent
   URL or `--math` for TeX equations. It refuses to overwrite existing posts.
4. Preview with `python3 -m http.server 8000`, then open
   `http://localhost:8000/blog/`. Commit the new page, images, and updated
   index, manifest and sitemap. Push or merge to the Pages branch when ready.

For edits, change the post HTML directly. If you edit its listing in
`blog/posts.json`, run `python3 tools/blog.py rebuild`. Keep existing
permalinks when editing published articles.
