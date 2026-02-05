import paramiko
import time
import getpass

def read_until_prompt(conn, prompt="#"):
    output = ""
    while True:
        time.sleep(1)
        if conn.recv_ready():
            data = conn.recv(4096).decode("utf-8", errors="ignore")
            output += data
            if "--More--" in data:
                conn.send(" ")  
            if data.strip().endswith(prompt):
                break
        else:
            break
    return output

host = input("HOST: ")
user = input("USER: ")
password = getpass.getpass("PASS: ")

commands = ["show interfaces status", "show version"]

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print(f"Verbinding maken met {host}...")
    client.connect(host, username=user, password=password, look_for_keys=False, allow_agent=False)

    conn = client.invoke_shell()
    time.sleep(2)
    conn.recv(65535)  

    with open("switch_output.txt", "w", encoding="utf-8") as f:
        for cmd in commands:
            print(f" Bezig met: {cmd}")
            conn.send(cmd + "\n")
            output = read_until_prompt(conn)
            f.write(f"\n--- {cmd} ---\n")
            f.write(output)
            print(f" Klaar met: {cmd}")

    print("\nDe output is opgeslagen in 'switch_output.txt'.")

except Exception as e:
    print(f"Er is een fout opgetreden: {e}")

finally:
    client.close()
