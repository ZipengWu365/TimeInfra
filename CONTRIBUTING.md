# Suggest a field correction

1. Open the Model & Architecture Hub, select a resource, expand Details & sources, then choose Suggest field correction.
2. Check the stable resource ID and current value. Enter a single corrected field.
3. Link an official HTTPS source. Prefer a specific commit and line or versioned release. Disclose any affiliation.
4. Save the patch locally. It contains JSON Patch test operations for the ID and original value, followed by one replacement. Evidence and affiliation are review metadata on the replacement. Use catalog_v3.json from the same preview. Never remove the test operations to force a patch.
5. Review the JSON, then choose Email this patch to the maintainer, or send the saved file to zxw365@student.bham.ac.uk. No account or data upload is required to generate it. The page sends nothing by itself.

To suggest a missing tool, dataset or model, email zxw365@student.bham.ac.uk with a link to its official source.

## Maintainer checks

Verify the evidence and field type, handle dependent metadata together, run the offline checks and review the generated diff. A correction to a revision also requires rechecking related configuration and licence links. Never run code from a submission. Keep private records, credentials, model binaries, papers and personal data out of the registry.
