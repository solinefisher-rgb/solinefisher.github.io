require "jekyll"

# Minimal Mistakes calls {% include_cached %}. The real gem only supports
# Jekyll 3, so register the tag as a plain include instead.
module Jekyll
  class IncludeCachedTag < Jekyll::Tags::IncludeTag; end
end
Liquid::Template.register_tag("include_cached", Jekyll::IncludeCachedTag)