// Passes an edited image from the Fool-It lab to the Check page across one client-side navigation.
let pending = null;
export const setPendingCheck = (file, note) => { pending = { file, note }; };
export const takePendingCheck = () => { const p = pending; pending = null; return p; };
