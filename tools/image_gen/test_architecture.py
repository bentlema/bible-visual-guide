import unittest

from check_architecture import check_change, check_diagrams


class ArchitectureTests(unittest.TestCase):
    def test_runtime_changes_need_a_fresh_review(self):
        for path in ("tools/image_gen/guide_intake.py", "scripts/series_protocol.py"):
            with self.subTest(path=path):
                check_change([path], "+Diagram review — The wire format is unchanged.")
                for patch in ("", "-Diagram review — Removed", "+Diagram review —  ", "+Other note"):
                    with self.assertRaises(ValueError):
                        check_change([path], patch)
        check_change(["tools/image_gen/test_pipeline.py", "tools/image_gen/BIBLE.md"], "")

    def test_queue_order_release_gate_and_private_links(self):
        files = ("production.svg", "overview.svg", "infrastructure.svg", "PRODUCTION.md")
        doc = """| Queue, with sandbox prefix | Job |
| `incoming-requests` | Start |
| `completed` | Finish |

```mermaid
flowchart TD
    A["Incoming requests"] --> B["Completed"]
```

```mermaid
stateDiagram-v2
    AwaitRelease --> Incoming
```
""" + "".join(f"[{f}](https://github.com/bentlema/terraform/blob/main/aws/render/{f})" for f in files)
        stages = ("incoming-requests", "completed")
        check_diagrams(doc, stages)
        for needle in (*files, "AwaitRelease", "Completed", "`completed`", "flowchart TD"):
            with self.subTest(needle=needle), self.assertRaises(ValueError):
                check_diagrams(doc.replace(needle, "other"), stages)
