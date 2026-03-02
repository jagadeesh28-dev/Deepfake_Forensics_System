# 🎬 END-TO-END DEMO: Upload → Review → Closure → Deletion

**Date:** February 10, 2026  
**System:** Deepfake Shield / Morph-Guard  
**Mode:** Full Lifecycle Testing with Auto-Retry  
**Status:** Starting

---

## 📋 DEMO FLOW (7 Steps)

### ✅ STEP 1: VICTIM UPLOADS MEDIA
**Objective:** Upload image file, verify case creation

**Demo Details:**
- Email: `victim@demo.local`
- File: Test image (PNG)
- Expected: Case ID returned, file saved

**Verification Checklist:**
- [ ] Upload request succeeds (HTTP 200)
- [ ] Response contains case_id
- [ ] File exists in uploads/ directory
- [ ] Database has new case record
- [ ] Case status = "Submitted"

---

### ✅ STEP 2: ADMIN DASHBOARD VERIFICATION
**Objective:** Admin logs in, sees new case

**Demo Details:**
- Admin Email: `admin@deepfakeshield.local`
- Admin Password: `Admin@123`
- Expected: Dashboard loads, case visible

**Verification Checklist:**
- [ ] Admin login returns JWT token
- [ ] Admin dashboard loads without errors
- [ ] New case appears in case list
- [ ] Case shows correct email and filename
- [ ] Case status displays "Submitted"
- [ ] No React console errors

---

### ✅ STEP 3: ADMIN ASSIGNS REVIEWER
**Objective:** Assign case to reviewer

**Demo Details:**
- Reviewer: `reviewer@demo.local`
- Expected: Case status changes to "Assigned"
- Expected: Assignment persists in DB

**Verification Checklist:**
- [ ] Assignment API call succeeds
- [ ] Case status updates to "Assigned"
- [ ] Database reflects assignment
- [ ] Admin dashboard shows "Assigned"
- [ ] Assignment persists on refresh

---

### ✅ STEP 4: REVIEWER DASHBOARD
**Objective:** Reviewer logs in, sees assigned case

**Demo Details:**
- Reviewer Email: `reviewer@demo.local`
- Reviewer Password: (will be created)
- Expected: Only assigned cases visible

**Verification Checklist:**
- [ ] Reviewer login succeeds
- [ ] Reviewer dashboard loads
- [ ] Assigned case appears
- [ ] No unauthorized cases visible
- [ ] Media file link/preview works
- [ ] No console errors

---

### ✅ STEP 5: REVIEWER CLOSES CASE
**Objective:** Submit review and close case

**Demo Details:**
- Review Notes: "Deepfake confirmed"
- Confidence: 95
- Decision: "Confirmed"
- Expected: Case status = "Closed"

**Verification Checklist:**
- [ ] Review submission API succeeds
- [ ] Case status changes to "Closed"
- [ ] Closure timestamp recorded
- [ ] Admin sees "Closed" status
- [ ] Review data saved in database

---

### ✅ STEP 6: MEDIA DELETION
**Objective:** Verify media file deleted on closure

**Demo Details:**
- Expected: File deleted from uploads/
- Expected: File path no longer exists
- Expected: No orphaned files

**Verification Checklist:**
- [ ] File does not exist in uploads/
- [ ] Database still has case record
- [ ] No error if file already missing
- [ ] Deletion logged
- [ ] No orphaned files in directory

---

### ✅ STEP 7: FINAL SYSTEM VERIFICATION
**Objective:** Verify system remains stable

**Demo Details:**
- Check: Upload directory state
- Check: Dashboards still work
- Check: No console errors
- Check: No backend exceptions

**Verification Checklist:**
- [ ] Upload directory is clean
- [ ] Closed cases have no media
- [ ] Admin dashboard loads
- [ ] Reviewer dashboard loads
- [ ] No React key warnings
- [ ] No hydration errors
- [ ] Backend logs are clean

---

## 📊 DEMO EXECUTION LOG

### STEP 1: VICTIM UPLOADS MEDIA
**Status:** ⏳ IN PROGRESS
**Time Started:** [To be filled]
**Checks:**
- [ ] Upload request
- [ ] Case creation
- [ ] File storage
- [ ] Database validation

**Result:** [To be filled]

---

### STEP 2: ADMIN DASHBOARD VERIFICATION
**Status:** ⏳ PENDING
**Time Started:** [To be filled]
**Checks:**
- [ ] Admin login
- [ ] Dashboard load
- [ ] Case visibility
- [ ] Status display

**Result:** [To be filled]

---

### STEP 3: ASSIGN REVIEWER
**Status:** ⏳ PENDING
**Time Started:** [To be filled]
**Checks:**
- [ ] Assignment API
- [ ] Status update
- [ ] DB persistence
- [ ] Refresh test

**Result:** [To be filled]

---

### STEP 4: REVIEWER DASHBOARD
**Status:** ⏳ PENDING
**Time Started:** [To be filled]
**Checks:**
- [ ] Reviewer login
- [ ] Dashboard load
- [ ] Case visibility
- [ ] Media access

**Result:** [To be filled]

---

### STEP 5: REVIEW AND CLOSE
**Status:** ⏳ PENDING
**Time Started:** [To be filled]
**Checks:**
- [ ] Review submission
- [ ] Status change
- [ ] Timestamp record
- [ ] Admin visibility

**Result:** [To be filled]

---

### STEP 6: MEDIA DELETION
**Status:** ⏳ PENDING
**Time Started:** [To be filled]
**Checks:**
- [ ] File deletion
- [ ] Verification
- [ ] DB retention
- [ ] Logging

**Result:** [To be filled]

---

### STEP 7: FINAL VERIFICATION
**Status:** ⏳ PENDING
**Time Started:** [To be filled]
**Checks:**
- [ ] Directory state
- [ ] Dashboard function
- [ ] Error logs
- [ ] Backend health

**Result:** [To be filled]

---

## 🔧 AUTO-RETRY LOG

**Total Attempts:** [To be filled]
**Failed Steps:** [To be filled]
**Fixes Applied:** [To be filled]
**Final Status:** [To be filled]

---

## 🎯 SUCCESS CRITERIA

Demo passes if ALL of the following are true:

- ✅ Step 1: Upload succeeds, case created, file saved
- ✅ Step 2: Admin sees case, dashboard clean
- ✅ Step 3: Case assigned, status updated
- ✅ Step 4: Reviewer sees case, media accessible
- ✅ Step 5: Case closed, review saved
- ✅ Step 6: Media file deleted
- ✅ Step 7: System remains stable

---

## 📝 NOTES

- Demo uses test data only
- All steps must pass in single run
- If any step fails, restart from Step 1
- Document all failures and fixes
- Final demo should be repeatable

