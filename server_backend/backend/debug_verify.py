import sys
try:
    import verify_risk_engine
    verify_risk_engine.run_tests()
except Exception as e:
    import traceback
    with open("debug_err.txt", "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
        f.write("\n\n")
        f.write(str(e))
