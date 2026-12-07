# Historical reference code

These files preserve the recovered workflow examples, diagnostics, and packaging
helpers. Personal input and installation paths were changed for publication.
The active, supported entry points are under <code>python/</code> and
<code>matlab/</code>.

Archives retain assumptions, variable prerequisites, and original workflow layouts.
They are not all standalone commands for this new repository structure.
Use [the catalog](../docs/script_catalog.md) to identify each file and its inputs.

Some historical examples print normalized weights as spin populations. The
physical interpretation remains provisional; see [the workflow guide](../docs/workflow.md).
The three-species historical example orders HS first, while the active fitting
function starts with LS1.

Optional Python dependencies:

~~~powershell
py -m pip install -r requirements-archive.txt
~~~

The image-rendering helpers use Node.js and Sharp. Install Sharp in the archive
JavaScript folder before adapting them:

~~~powershell
cd archive/javascript
npm install sharp
~~~

Archived processing programs refer to private/local inputs and old report names.
They do not include actual experimental data.
