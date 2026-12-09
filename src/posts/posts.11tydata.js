module.exports = {
  layout: "post.njk",
  permalink: (data) => `/blog/${data.page.fileSlug}/`,
};
