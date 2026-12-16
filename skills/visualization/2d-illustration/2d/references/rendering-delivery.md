# Rendering and delivery

SVG default; Canvas for >1500 dynamic primitives or measured high-FPS need; hybrid shares camera and pointer transforms. Scale backing store by devicePixelRatio, retain CSS coordinates for hit testing. Inline fonts/images or use a Canvas draw mirror; do not taint export. Clamp wheel deltas, zoom around pointer, preserve focal world point on resize, allow reset and touch gestures. Dispose listeners, observers and animation frames.

Expose mount, resize, activate, deactivate, reset, dispose, renderAt(state,t), drawFrameToCanvas(ctx,w,h,state,t). Render read-only solver snapshots; never advance state from render. Export uses identical geometry, scale, visibility, labels and layers at explicit dimensions; restore live state even on error.
