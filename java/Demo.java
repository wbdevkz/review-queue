import java.time.Instant;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.IntFunction;
import java.util.stream.IntStream;

public class Demo {
    record Run(List<String> trace, String state) {}
    private static List<String> race(IntFunction<String> action) throws Exception {
        var pool=Executors.newFixedThreadPool(8);
        var gate=new CyclicBarrier(8);
        try {
            List<Callable<String>> tasks=IntStream.range(0,8).mapToObj(i->(Callable<String>)()->{
                gate.await(10,TimeUnit.SECONDS);
                return action.apply(i);
            }).toList();
            var results=new ArrayList<String>();
            for(var future:pool.invokeAll(tasks)) results.add(future.get());
            return results;
        } finally { pool.shutdownNow(); }
    }


    static Run run(boolean alternate) throws Exception {
        var q=new ReviewQueue();
        var r=race(i->q.claim("reviewer-"+(alternate?0:i)));
        return new Run(r,"Owner · "+q.owner());
    }

    static void equal(Object expected, Object actual) {
        if (!Objects.equals(expected,actual))
            throw new AssertionError("Expected "+expected+", got "+actual);
    }

    public static void main(String[] args) throws Exception {
        for (boolean alt : List.of(false,true)) {
            var run = run(alt);
            var trace = run.trace();
            equal(1,Collections.frequency(trace,"CLAIMED"));
            equal(7,Collections.frequency(trace,alt?"REPLAY":"TAKEN"));
            System.out.println((alt?"Alternate":"Baseline")+" → "+run);
        }
    }
}
