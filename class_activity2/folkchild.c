#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#include <stdlib.h>

int main() {
    pid_t pid;
    int status;

    // Create a child process using fork()
    pid = fork();

    if (pid < 0) {
        // Fork failed
        fprintf(stderr, "Fork failed\n");
        return 1;
    } else if (pid == 0) {
        // Child process
        printf("Child process: Running ls command\n");
        
        // Use exec() to run the ls program
        char *args[] = {"ls", "-l", NULL};  // ls -l command
        execvp("ls", args);
        
        // If exec returns, there was an error
        fprintf(stderr, "exec failed\n");
        exit(1);
    } else {
        // Parent process
        printf("Parent process: Waiting for child to complete\n");
        
        // Wait for the child process to complete
        wait(&status);
        
        printf("Parent process: Child completed\n");
    }

    return 0;
}
