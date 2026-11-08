import { Outlet } from "react-router";

/** Sign-in, register and password reset bring their own full-screen design. */
export function PublicLayout() {
  return (
    <div className="af">
      <Outlet />
    </div>
  );
}
