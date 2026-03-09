try:
    import zvec
    print("✅ Zvec loaded successfully")
except ImportError:
    print("❌ Zvec not found. Check GitHub repo for install command.")
    print("FALLBACK: Switching to ChromaDB as requested.")
