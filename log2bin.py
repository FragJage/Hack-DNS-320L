import re
lm=0
lt=0
with open('dump.log', 'r') as f_in, open('dump.bin', 'wb') as f_out:
    for line in f_in:
        lt += 1
        match = re.search(r'^([0-9a-f]{8}):\s+((?:[0-9a-f]{2}\s+){16})', line.lower())
        if match:
            lm += 1
            bytes_str = match.group(2).split()
            bytes = bytes.fromhex(''.join(bytes_str))
            f_out.write(bytes)

print(f"Total de lignes lues : {lt}")
print(f"Total de lignes converties : {lm}")
print("Conversion terminée !")
