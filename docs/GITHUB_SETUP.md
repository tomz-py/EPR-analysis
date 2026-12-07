# Put this project in a new GitHub repository

## Suggested details

- Repository name: <code>isdg-epr-analysis</code>
- Description: <code>MATLAB and Python workflows for EPR buffer subtraction, plotting, approximate g values, and provisional EasySpin fitting.</code>
- Choose Public or Private according to your intended audience.

## Upload using the GitHub website

1. Extract <code>isdg-epr-analysis-github.zip</code> on your computer.
2. Open [GitHub's new repository page](https://github.com/new).
3. Enter the repository name and description and choose its visibility.
4. Create an empty repository. The prepared files already contain the README and Git configuration files.
5. In the empty repository, choose the link for uploading existing files. For a repository with files, use Add file, then Upload files.
6. Open the extracted <code>isdg-epr-analysis</code> folder and upload its contents, including README.md and the folders. Keep README.md at the repository root.
7. Use the commit message <code>Add EPR analysis workflows and script guide</code> and save the upload.

Upload the extracted contents, rather than the ZIP as the only repository file.
For a web upload, omit the empty <code>data/local</code> and <code>results</code>
folders if your browser does not preserve their marker files; the workflows create
output folders, and you can create the local input folder on your computer.

## Optional command-line route

From inside the extracted project folder, with Git installed:

~~~powershell
git init -b main
git add .
git commit -m "Add EPR analysis workflows and script guide"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/isdg-epr-analysis.git
git push -u origin main
~~~

Replace YOUR_GITHUB_USERNAME with your own account name. These commands assume
you created an empty repository and are already able to authenticate to GitHub.
No account name or remote repository has been filled in for you.

Local measurements belong in <code>data/local/</code>; generated files belong in
<code>results/</code>. Git ignores their contents. A web uploader does not apply
local Git ignore rules, so upload the prepared source snapshot before adding local measurements.

Choose a project license if you want to state explicit reuse permissions.

Source: [GitHub's file-upload documentation](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository).
