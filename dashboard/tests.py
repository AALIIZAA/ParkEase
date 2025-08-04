"""def gen_frames():
    frame_count = 0  # For debugging saved frames

    while True:
        with lock:
            success, frame = cap.read()
        if not success:
            continue  # Skip if no frame

        # ✅ Print frame shape for resolution debugging
        print(f"[DEBUG] Frame shape: {frame.shape}")

        # 🧠 Run detection
        detect_slot_status_and_update_db(frame)

        # 🎨 Draw slots with color-coded boxes
        for slot_name, (x1, y1, x2, y2) in slot_regions.items():
            try:
                # 🔍 Fetch slot from DB
                slot = parkingslot.objects.get(slot_number__iexact=slot_name)
                status = slot.status.strip().lower()

                if status == 'booked':
                    color = (0, 255, 255)  # Yellow
                elif status == 'occupied':
                    color = (0, 0, 255)    # Red
                elif status == 'available':
                    color = (0, 255, 0)    # Green
                else:
                    color = (255, 255, 255)  # White fallback

                # ✅ Debug: Confirm drawing logic
                print(f"[DRAW] {slot_name} → {status} at ({x1},{y1}) to ({x2},{y2})")

                # ✅ Improved visibility: thicker rectangles + bigger text
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                cv2.putText(frame, slot.slot_number, (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            except Exception as e:
                # ⚠️ Debug DB fetch issues
                print(f"[ERROR] Drawing slot {slot_name}: {e}")
                # Optional: Draw fallback box even if DB fails
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 1)
                cv2.putText(frame, slot_name, (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                continue

        # ✅ Optionally save a debug frame locally every 100 frames
        if frame_count % 100 == 0:
            cv2.imwrite(f"debug_frame_{frame_count}.jpg", frame)
        frame_count += 1

        # Resize for output stream
        frame = cv2.resize(frame, (640, 480))
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        # Stream
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
"""""