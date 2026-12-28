import java.util.concurrent.atomic.AtomicReference;

final class ReviewQueue {
    private final AtomicReference<String> owner=new AtomicReference<>();
    String claim(String name) {
        if (name==null || name.isBlank()) throw new IllegalArgumentException();
        if (owner.compareAndSet(null,name)) return "CLAIMED";
        return owner.get().equals(name)?"REPLAY":"TAKEN";
    }
    String owner() { return owner.get(); }
}
