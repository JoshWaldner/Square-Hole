# Publishing a Square-Hole release

Set `version` in `SquareHole.manifest` to the version you want to publish.
Keep the existing add-in ID. Commit the manifest, then create and push a
matching numeric tag such as `v1.0.0` for manifest version `1.0.0`.

Download `SquareHole-1.0.0-windows.zip` from the **Artifacts** section of the
**Package Square-Hole** workflow run for that tag. To build the same ZIP
locally, run this command from the repository root with Git and Python 3.12.

```sh
python scripts/package.py --tag v1.0.0
```

The local build writes the ZIP to `dist/`. The workflow also checks the
manifest, archive layout and Python syntax on pull requests and branch pushes.

Publish a stable GitHub Release for the tag. Upload the ZIP under **Assets**
so Community Store can verify and install it. The automatically generated
**Source code (zip)** archive is for source downloads.

The ZIP contains one top-level `SquareHole/` folder with
`SquareHole.manifest`, `SquareHole.py`, `config.py`, the `SquareHole/` Python
package and resources, and `lib/`. Keep `supportedOS` set to `windows` while
Windows is the only supported platform.

[Community Store packaging requirements](https://github.com/4FusionLab/CommunityStore/blob/main/docs/PUBLISHER_GUIDE.md#package-and-publish-a-release)
