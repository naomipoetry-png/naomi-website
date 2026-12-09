module.exports = function (cfg) {
  cfg.addPassthroughCopy({ "src/index.html": "index.html" });
  cfg.addPassthroughCopy("src/css");
  cfg.addPassthroughCopy("src/images");
  cfg.addPassthroughCopy("src/admin");
  cfg.ignores.add("src/index.html");
  cfg.ignores.add("src/admin/**");

  cfg.addCollection("posts", (api) =>
    api.getFilteredByGlob("src/posts/*.md").filter((p) => !p.data.draft).sort((a, b) => b.date - a.date)
  );
  cfg.addFilter("heDate", (d) =>
    new Date(d).toLocaleDateString("he-IL", { day: "numeric", month: "long", year: "numeric" })
  );

  return { dir: { input: "src", output: "_site", includes: "_includes" }, markdownTemplateEngine: false };
};
