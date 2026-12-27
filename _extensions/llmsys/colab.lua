-- {{< colab labs/gpu/07-attention-kernels/lab.ipynb >}}
-- Builds an "Open in Colab" link into the cohort code repo named by `code-repo` metadata.
return {
  ["colab"] = function(args, kwargs, meta)
    local path = pandoc.utils.stringify(args[1])
    local repo = meta["code-repo"] and pandoc.utils.stringify(meta["code-repo"]) or "sysforllms/code"
    local url = "https://colab.research.google.com/github/" .. repo .. "/blob/main/" .. path
    if quarto.doc.is_format("html") then
      return pandoc.RawInline("html",
        '<a class="colab-badge" href="' .. url .. '"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>')
    end
    return pandoc.Link("Open in Colab", url)
  end
}
