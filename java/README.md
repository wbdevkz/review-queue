# Who owns the review?

Java 17–21 · [Decision logic](ReviewQueue.java) · [Executable checks](Demo.java)

Eight workers claim one ticket using atomic compare-and-set. Repeating the winning identity replays the claim.

From this directory run `sh run.sh` with JDK 17 or 21. The program checks **Different reviewers** and **Same reviewer** and prints both traces. A failed invariant exits with a nonzero status.

This standalone port isolates the core decision using in-memory state. The original interface and storage remain in the parent project. The [Spring Boot lab](https://wbdevkz.github.io/java-backend-lab/#ReviewQueue) presents the same cases. Synthetic examples developed with Codex.
