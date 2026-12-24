# Reading each kind of source

Start every source from its own map of topics, because the map is the inventory and saves
reading pages that no theme needs. For each source, write down the name, the version and
where it came from; the "Version" line of each section says where to find it.

## Documentation site

- **Map:** look for `/llms.txt`, `/sitemap.xml`, the navigation sidebar of the home page, or
  a "Table of contents" page, in that order. `llms.txt` and the sidebar are grouped by the
  authors; a sitemap is only a list, so group its addresses by path and leave out the API
  reference paths (`/api/`), which can fill most of it. When the sidebar is built by
  JavaScript and comes back empty, look for the file it loads (DocFX sites have `toc.json`
  or `toc.yml` beside the page), then use the section index pages and the cards on the home
  page as the map.
- **Reading:** read index and overview pages first, then the pages each theme needs, at most
  40 per round. Skip release notes, blog posts, changelog entries older than the current
  version and pages for other versions, unless the user asks.
- **Version:** the version selector, the path (`/v3.8/`), the footer or the latest release
  notes. Without one, write "version not stated" and the date you read it. When pages state
  different versions and the site has no selector, use the version the main getting-started
  guide states, name the other versions on the Source line, and keep older steps as pitfalls
  ("this page still uses X") instead of skipping them.
- **Blocked pages:** when a page will not load or the site refuses the fetch, list it as not
  read. Do not go to a cache, an archive or a mirror yourself. If your fetch tool serves its
  own stored copy and says so, you may use it, but note the copy's date: the oldest one goes
  on the Source line.
- **API reference pages:** a generated reference (one page per class or method) is lookup
  material. Use it to check names and signatures, not as the list of themes.

## OpenAPI or Swagger spec

- **Getting the file:** the script needs the spec's raw text. Save it into a new, empty
  folder by download, or let the user give the file (or its contents on stdin with `-` as
  the path). If your only fetch tool summarizes pages and the user cannot give the file,
  rebuilding the spec from the summaries loses fields: do it only when the user agrees, and
  say on each skill's Source line that the spec was rebuilt from summaries.
- **Map:** run `python scripts/openapi_groups.py <spec.json|spec.yaml>`. It groups
  operations by `x-tagGroups` when the spec has them, then by tag, then by the first path
  segment after version prefixes, and lists for each group its operations, the schemas it
  uses (followed through `$ref`, nested ones included), the security each operation needs and
  the nearest group to merge a small one into. Add `--json` for the raw data. Run Python on a
  downloaded spec in isolated mode: `python3 -I <skill folder>/scripts/openapi_groups.py
  <spec>`.
- **Reading:** read `info.description`, `securitySchemes`, `servers` and shared error
  schemas once, for the basics skill. Read the operations' summaries and descriptions per
  group; parameter lists go to `references/` only when a skill needs them to work.
- **Version:** `info.version`, and the spec's address or file name.
- **YAML:** the script reads YAML when PyYAML is installed; otherwise convert the file to
  JSON first.

## .NET XML documentation or NuGet package

- **Where it is:** a project writes `<AssemblyName>.xml` next to the assembly when
  `GenerateDocumentationFile` is on. A NuGet package (`.nupkg`) is a zip: the XML is under
  `lib/<target framework>/`, beside the `.dll`, and the version is in the `.nuspec` file.
- **Map:** each `<member name="...">` starts with a prefix: `T:` type, `M:` method, `P:`
  property, `F:` field, `E:` event. Count the types per namespace to see the shape:

  ```bash
  python -c "import re,sys,collections as c; t=re.findall(r'name=\"T:([\w.]+)\.\w+',open(sys.argv[1],encoding='utf-8').read()); print(c.Counter(t).most_common())" Package.xml
  ```

- **Reading:** read the `<summary>` and `<remarks>` of the main types of each namespace, and
  the package's README or project site for how the types are used together. The XML says
  what each member does, not the order of calls a task needs, so look for that in samples or
  guides.
- **Version:** the `.nuspec` `<version>`, or the assembly version of the project.

## Folder of Markdown

- **Map:** use the folder's own index when there is one (`SUMMARY.md`, `mkdocs.yml`,
  `sidebars.js`, `_toc.yml`, a `README.md` with links), otherwise the folder tree and each
  file's first heading:

  ```bash
  find docs -name '*.md' | sort | while read -r f; do printf '%s\t%s\n' "$f" "$(grep -m1 '^#' "$f")"; done
  ```

- **Reading:** read index files first. Front matter (`title`, `tags`, `sidebar_position`)
  often shows the authors' grouping.
- **Version:** the repository tag or commit, the package version, or the date of the latest
  change (`git log -1 --format=%cs -- docs`).
