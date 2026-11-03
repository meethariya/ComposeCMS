# Media Domain Skill

## Domain

Media is a content-tree node linked to persisted Cloudinary asset metadata. The
admin uploads the binary using a backend-generated signed upload configuration;
the CMS stores the returned asset identifiers and URL/version data.

## Agent Guidance

This file describes the Media domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Never expose the Cloudinary API secret to clients. Signed upload details are
  produced by the backend service using application settings.
- Preserve the association between the media record and its node.
- Media deletion goes through `NodeUtil.delete`, which deletes the remote
  Cloudinary asset before deleting the node record. Keep remote failures visible
  and preserve transaction behavior.
- The media copy path clones CMS metadata for a new node; it is not a binary
  upload workflow. Verify desired remote-asset semantics before changing copy
  behavior.
- Keep upload/update signature parameters aligned with the existing Cloudinary
  flow and avoid adding REST CMS endpoints; GraphQL remains the CMS API.

## Source of Truth

- Persisted media metadata: `models.py`
- Upload signatures and media lifecycle: `service.py`
- GraphQL contract and mapping: `graphql.py`, `resolvers.py`, `mapper.py`
- Shared node behavior and external deletion: `nodes` skill and `NodeUtil`
- Admin upload integration: the relevant media editor and GraphQL operations

## Recent Change Guidance

- Media service behavior has focused pytest coverage. Preserve Node identity,
  URL/version metadata, signed-upload parameters, and node/media relationships.
