# include  <unistd.h>
int main(){
	const char*message = "Helo, System Call!\n";
	write(1, message, 19);
	return 0;
}
