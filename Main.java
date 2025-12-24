import java.util.concurrent.locks.Lock;
import java.util.concurrent.locks.ReentrantLock;

class Bank {
    private static int balance = 0;
    private static Lock lock = new ReentrantLock();
    
    public void deposit() {
        try {
            Thread.sleep(5000);  // Simulates delay
        } catch (InterruptedException e) {
            e.printStackTrace();
        }
        balance += 100;
    }
    
    public void withdraw() {
        balance -= 100;
    }
    
    public int getValue() {
        return balance;
    }
    
    public void run() {
        lock.lock();
        try {
            deposit();
            System.out.println("Value for Thread after deposit " + Thread.currentThread().getName() + " " + getValue());
            withdraw();
            System.out.println("Value for Thread after withdraw " + Thread.currentThread().getName() + " " + getValue());
        } finally {
            lock.unlock();
        }
    }
}

public class Main {
    public static void main(String[] args) {
        Bank bankInstance = new Bank();
        while (true) {
        
        Thread t1 = new Thread(() -> bankInstance.run(), "Thread1");
        Thread t2 = new Thread(() -> bankInstance.run(), "Thread2");
        Thread t3 = new Thread(() -> bankInstance.run(), "Thread3");
        
        t1.start();
        t2.start();
        t3.start();
        
        try {
            t1.join();
            t2.join();
            t3.join();
        } catch (InterruptedException e) {
            e.printStackTrace();
        }
        
        System.out.println("Final balance: " + bankInstance.getValue());
        }
    }
}
