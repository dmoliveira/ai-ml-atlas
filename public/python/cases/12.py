# Will a longer context fit in memory?
# A decoder has 32 query heads and 32 layers. With 3 GiB reserved for cached keys and values, can it serve four 4,096-token sequences?
# Cache payload (MiB)
# Set batch to 4 and tokens to 6144, including the generated continuation. Which design now lands exactly on the cache budget? Would you promise that capacity?

batch = 1
tokens = 4096
layers = 32
width = 128
element_bytes = 2

def cache_mib(kv_heads):
    elements = 2 * layers * batch * tokens * kv_heads * width
    return elements * element_bytes / (2 ** 20)

rows = [("32 KV heads", cache_mib(32)), ("8 KV heads", cache_mib(8)),
        ("1 KV head", cache_mib(1))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
