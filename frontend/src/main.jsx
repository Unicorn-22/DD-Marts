
import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  Navigate,
  useNavigate,
  useParams,
  useLocation,
  useSearchParams
} from "react-router-dom";

import {
  GoogleOAuthProvider,
  GoogleLogin
} from "@react-oauth/google";

import "bootstrap/dist/css/bootstrap.min.css";
import "./style.css";

import {
  api,
  errorText,
  Ctx,
  useApp,
  Load,
  Grid,
  Pic,
  Logo
} from "./core";

import {
  Welcome,
  Home,
  Product,
  BottomNav
} from "./fashion";


function Listing({ type }) {
  const [p, set] = useSearchParams();

  const up = (k, v) => {
    const n = new URLSearchParams(p);
    n.set(k, v);
    set(n);
  };

  return <>
    <h1>{type === "products" ? "Products" : "Restaurants"}</h1>

    <div className="d-flex flex-wrap gap-2 mb-3">
      <input
        className="form-control w-auto"
        placeholder="Search"
        value={p.get("search") || ""}
        onChange={e => up("search", e.target.value)}
      />

      <Load url="/categories/">
        {c => (
          <select
            className="form-select w-auto"
            value={p.get("category") || ""}
            onChange={e => up("category", e.target.value)}
          >
            <option value="">All categories</option>
            {c.filter(x => x.kind + "s" === type).map(x => (
              <option key={x.id} value={x.id}>{x.name}</option>
            ))}
          </select>
        )}
      </Load>

      {type === "products" && (
        <select
          className="form-select w-auto"
          value={p.get("sort") || ""}
          onChange={e => up("sort", e.target.value)}
        >
          <option value="">Latest</option>
          <option value="low">Price: low to high</option>
          <option value="high">Price: high to low</option>
          <option value="best">Best selling</option>
        </select>
      )}
    </div>

    <Grid url={`/${type}/?${p}`} type={type} />
  </>;
}


function Restaurant() {
  const { id } = useParams();
  const [cat, set] = useState("");

  return <>
    <Load url={`/restaurants/${id}/`}>
      {r => (
        <div className="tile mb-3">
          <Pic o={r} />
          <h1>{r.name}</h1>
          <p>{r.description}</p>
          <p>
            {r.location}<br />
            {r.phone}<br />
            {r.hours}<br />
            Rated {r.rating}
          </p>
        </div>
      )}
    </Load>

    <Load url="/categories/">
      {c => (
        <select
          className="form-select w-auto mb-3"
          value={cat}
          onChange={e => set(e.target.value)}
        >
          <option value="">Whole menu</option>
          {c.filter(x => x.kind === "food").map(x => (
            <option value={x.id} key={x.id}>{x.name}</option>
          ))}
        </select>
      )}
    </Load>

    <Grid
      url={`/foods/?restaurant=${id}&category=${cat}`}
      type="foods"
    />
  </>;
}


function Cart() {
  const { cart, change } = useApp();

  if (!cart) return <p>Loading cart…</p>;

  return <>
    <h1>Your cart</h1>

    {!cart.product.items.length && !cart.food.items.length && (
      <p>
        Your cart is empty. <Link to="/products">Shop products</Link> or{" "}
        <Link to="/restaurants">order food</Link>.
      </p>
    )}

    {["product", "food"].map(k =>
      cart[k].items.length > 0 && (
        <div className="tile mb-3" key={k}>
          <h2>{k === "food" ? "Food order" : "Shopping order"}</h2>

          {cart[k].items.map(i => (
            <div
              className="d-flex flex-wrap gap-2 align-items-center mb-2"
              key={i.id}
            >
              <span className="me-auto">
                {i.name}, ₹{i.price}
                {!i.ok && <b className="text-danger"> unavailable</b>}
              </span>

              <button
                className="btn btn-sm btn-outline-dark"
                disabled={i.quantity < 2}
                onClick={() => change(i.id, i.quantity - 1)}
              >
                −
              </button>

              {i.quantity}

              <button
                className="btn btn-sm btn-outline-dark"
                onClick={() => change(i.id, i.quantity + 1)}
              >
                +
              </button>

              <button
                className="btn btn-sm btn-link text-danger"
                onClick={() => change(i.id, 0)}
              >
                Remove
              </button>
            </div>
          ))}

          <p>
            Subtotal ₹{cart[k].subtotal}<br />
            Delivery ₹{cart[k].delivery}<br />
            <b>Total ₹{cart[k].total}</b>
          </p>

          <Link className="btn btn-dd" to={"/checkout/" + k}>
            Checkout
          </Link>
        </div>
      )
    )}
  </>;
}


function Checkout() {
  const { kind } = useParams();
  const { user, cart, refresh, say } = useApp();
  const go = useNavigate();
  const [busy, set] = useState(false);

  if (!cart?.[kind]?.items.length) {
    return (
      <p>
        Nothing to check out. <Link to="/cart">View cart</Link>
      </p>
    );
  }

  const send = async e => {
    e.preventDefault();
    set(true);

    try {
      const { data } = await api.post("/orders/", {
        ...Object.fromEntries(new FormData(e.target)),
        kind
      });

      await refresh();
      go("/orders?placed=" + data.id);
    } catch (x) {
      say(errorText(x));
      set(false);
    }
  };

  return (
    <form className="tile" onSubmit={send}>
      <h1>Checkout</h1>

      {[
        ["name", "Customer name", user.full_name],
        ["phone", "Phone number", user.phone],
        ["address", "Delivery address", user.address],
        ["notes", "Order notes", ""]
      ].map(([n, l, v]) => (
        <label className="d-block mb-2" key={n}>
          {l}
          <input
            className="form-control"
            name={n}
            defaultValue={v}
            required={n !== "notes"}
          />
        </label>
      ))}

      {cart[kind].items.map(i => (
        <div key={i.id}>{i.quantity} × {i.name}</div>
      ))}

      <p>
        <b>Total ₹{cart[kind].total}</b><br />
        Payment: Cash on Delivery
      </p>

      <button className="btn btn-dd" disabled={busy}>
        Place order
      </button>
    </form>
  );
}


function Orders() {
  const { say } = useApp();
  const [v, set] = useState(0);
  const [p] = useSearchParams();

  const cancel = async id => {
    try {
      await api.post(`/orders/${id}/cancel/`);
      set(v + 1);
    } catch (e) {
      say(errorText(e));
    }
  };

  return <>
    <h1>My orders</h1>

    {p.get("placed") && (
      <div className="alert alert-success">
        Order #{p.get("placed")} is placed. Pay when it arrives.
      </div>
    )}

    <Load url={"/orders/?v=" + v}>
      {d => d.length ? d.map(o => (
        <details className="tile mb-2" key={o.id}>
          <summary>
            Order #{o.id}, ₹{o.total}, {o.status}
          </summary>

          {o.items.map((i, n) => (
            <div key={n}>
              {i.quantity} × {i.name}, ₹{i.price}
            </div>
          ))}

          <p>
            {o.name}, {o.phone}<br />
            {o.address}<br />
            {new Date(o.created).toLocaleString()}
          </p>

          {["Pending", "Confirmed"].includes(o.status) && (
            <button
              className="btn btn-outline-danger"
              onClick={() => cancel(o.id)}
            >
              Cancel order
            </button>
          )}
        </details>
      )) : <p>No orders yet.</p>}
    </Load>
  </>;
}


// UPDATED ACCOUNT + GOOGLE LOGIN / SIGNUP

function Account({ mode }) {
  const {
    user,
    setUser,
    login,
    googleLogin,
    say,
    logout
  } = useApp();

  const go = useNavigate();

  const fields = {
    login: ["email", "password"],
    register: [
      "full_name",
      "email",
      "phone",
      "password",
      "confirm",
      "address"
    ],
    profile: ["full_name", "email", "phone", "address"]
  }[mode];

  const send = async e => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(e.target));

    try {
      if (mode === "profile") {
        setUser((await api.patch("/profile/", d)).data);
        say("Profile saved");
      } else {
        if (mode === "register") {
          if (d.password !== d.confirm) {
            return say("Passwords do not match.");
          }

          await api.post("/register/", d);
        }

        await login(d);
        go("/");
      }
    } catch (x) {
      say(errorText(x));
    }
  };

  const handleGoogleSuccess = async response => {
    try {
      await googleLogin(response.credential);
      go("/");
    } catch (x) {
      say(errorText(x));
    }
  };

  const title = {
    login: "Welcome Back!",
    register: "Create Your Account",
    profile: "My Profile"
  }[mode];

  const subtitle = {
    login: "Sign in to continue shopping with DD-Mart’s.",
    register: "Create an account and enjoy shopping with us.",
    profile: "Manage your personal account details."
  }[mode];

  return (
    <section className="auth-wrapper">
      <div className="auth-card">

        <div className="auth-brand">
          <Logo width={155} />
        </div>

        <div className="auth-heading">
          <h1>{title}</h1>
          <p>{subtitle}</p>
        </div>

        <form onSubmit={send} key={mode}>
          {fields.map(f => (
            <label className="auth-field" key={f}>
              <span>
                {f === "confirm"
                  ? "Confirm Password"
                  : f.replace("_", " ").replace(/\b\w/g, c => c.toUpperCase())}
              </span>

              <input
                className="form-control"
                name={f}
                required
                type={
                  ["password", "confirm"].includes(f)
                    ? "password"
                    : f === "email"
                      ? "email"
                      : "text"
                }
                placeholder={
                  f === "email"
                    ? "Enter your email address"
                    : f === "password"
                      ? "Enter your password"
                      : f === "confirm"
                        ? "Re-enter your password"
                        : `Enter ${f.replace("_", " ")}`
                }
                defaultValue={mode === "profile" ? user?.[f] || "" : ""}
                autoComplete={
                  f === "email"
                    ? "email"
                    : f === "password"
                      ? mode === "login"
                        ? "current-password"
                        : "new-password"
                      : "off"
                }
              />
            </label>
          ))}

          {mode === "login" && (
            <div className="auth-forgot">
              <span>Keep your account details secure.</span>
            </div>
          )}

          <button className="auth-submit" type="submit">
            {{
              login: "Log in",
              register: "Create account",
              profile: "Save changes"
            }[mode]}
          </button>
        </form>

        {(mode === "login" || mode === "register") && (
          <>
            <div className="auth-divider">
              <span></span>
              <span className="auth-or">OR</span>
              <span></span>
            </div>

            <div className="auth-google">
              <GoogleLogin
                onSuccess={handleGoogleSuccess}
                onError={() => say("Google login failed. Please try again.")}
              />
            </div>

            <div className="auth-switch">
              {mode === "login" ? (
                <>
                  Don’t have an account?{" "}
                  <Link to="/register">Create account</Link>
                </>
              ) : (
                <>
                  Already have an account?{" "}
                  <Link to="/login">Log in</Link>
                </>
              )}
            </div>
          </>
        )}

        {mode === "profile" && (
          <div className="auth-profile-links">
            <Link to="/orders">My orders</Link>
            {user?.is_staff && (
              <Link to="/dashboard">Admin dashboard</Link>
            )}
            <Link to="/about">About us</Link>
            <Link to="/contact">Contact us</Link>
            <button type="button" onClick={logout}>Log out</button>
          </div>
        )}
      </div>

      <p className="auth-bottom-text">
        © DD-Mart’s | Shop Smart, Live Better
      </p>
    </section>
  );
}


const Dashboard = () => <>
  <h1>Admin dashboard</h1>

  <p>
    <a href={api.defaults.baseURL.replace(/api$/, "admin/")}>
      Manage users, catalogue and orders
    </a>
  </p>

  <Load url="/stats/">
    {({ recent, ...s }) => <>
      <div className="row g-3">
        {Object.entries(s).map(([k, v]) => (
          <div className="col-6 col-md-4" key={k}>
            <div className="tile">
              {k}
              <h2>{v}</h2>
            </div>
          </div>
        ))}
      </div>

      <h2 className="mt-3">Recent orders</h2>

      {recent.map(o => (
        <p key={o.id}>
          #{o.id} {o.name}, ₹{o.total}, {o.status}
        </p>
      ))}
    </>}
  </Load>
</>;


const Text = ({ title, children }) => (
  <div className="tile">
    <h1>{title}</h1>
    <p>{children}</p>
  </div>
);


function App() {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(!localStorage.getItem("token"));
  const [cart, setCart] = useState(null);
  const [msg, say] = useState("");

  const go = useNavigate();
  const { pathname } = useLocation();

  const refresh = async () => {
    setCart((await api.get("/cart/")).data);
  };

  const load = async () => {
    setUser((await api.get("/profile/")).data);
    await refresh();
  };

  useEffect(() => {
    if (!ready) {
      load()
        .catch(e => say(errorText(e)))
        .finally(() => setReady(true));
    }
  }, []);

  useEffect(() => {
    if (msg) {
      const t = setTimeout(() => say(""), 3500);
      return () => clearTimeout(t);
    }
  }, [msg]);

  const login = async d => {
    localStorage.setItem(
      "token",
      (await api.post("/login/", {
        email: d.email.toLowerCase(),
        password: d.password
      })).data.access
    );

    await load();
  };

  const googleLogin = async credential => {
    const { data } = await api.post("/google-login/", {
      credential
    });

    localStorage.setItem("token", data.access);

    await load();
  };

  const logout = () => {
    localStorage.removeItem("token");
    setUser(null);
    setCart(null);
    go("/");
  };

  const add = async (kind, id, opts) => {
    if (!user) return go("/login");

    try {
      setCart(
        (await api.post("/cart/", {
          kind,
          id,
          ...opts
        })).data
      );

      say("Added to cart");
      return true;
    } catch (e) {
      say(errorText(e));
    }
  };

  const change = async (id, q) => {
    try {
      setCart(
        (await (
          q
            ? api.patch(`/cart/${id}/`, { quantity: q })
            : api.delete(`/cart/${id}/`)
        )).data
      );
    } catch (e) {
      say(errorText(e));
    }
  };

  const guard = el => user ? el : <Navigate to="/login" />;

  const count = cart
    ? cart.product.items.length + cart.food.items.length
    : 0;

  if (!ready) {
    return <div className="spinner-border m-5" />;
  }

  return (
    <Ctx.Provider
      value={{
        user,
        setUser,
        cart,
        add,
        change,
        refresh,
        say,
        login,
        googleLogin,
        logout
      }}
    >
      {pathname !== "/welcome" && (
        <nav className="top py-3 d-none d-md-block">
          <div className="container d-flex flex-wrap gap-3 align-items-center">
            <Logo className="me-auto" width={150} />

            <Link to="/products">Shop</Link>
            <Link to="/restaurants">Food</Link>
            <Link to="/cart">Cart ({count})</Link>

            {user ? <>
              <Link to="/orders">Orders</Link>
              <Link to="/profile">Profile</Link>

              {user.is_staff && (
                <Link to="/dashboard">Admin</Link>
              )}

              <a
                href="#"
                onClick={e => {
                  e.preventDefault();
                  logout();
                }}
              >
                Log out
              </a>
            </> : <>
              <Link to="/login">Log in</Link>
              <Link to="/register">Register</Link>
            </>}
          </div>
        </nav>
      )}

      <main className={pathname === "/welcome" ? "" : "container py-3 app"}>
        <Routes>
          <Route path="/welcome" element={<Welcome />} />
          <Route path="/" element={<Home />} />

          <Route
            path="/products"
            element={<Listing key="p" type="products" />}
          />

          <Route path="/products/:id" element={<Product />} />

          <Route
            path="/restaurants"
            element={<Listing key="r" type="restaurants" />}
          />

          <Route path="/restaurants/:id" element={<Restaurant />} />

          <Route path="/cart" element={guard(<Cart />)} />

          <Route
            path="/checkout/:kind"
            element={guard(<Checkout />)}
          />

          <Route path="/orders" element={guard(<Orders />)} />

          <Route
            path="/profile"
            element={guard(<Account mode="profile" />)}
          />

          <Route
            path="/login"
            element={<Account mode="login" />}
          />

          <Route
            path="/register"
            element={<Account mode="register" />}
          />

          <Route
            path="/dashboard"
            element={
              user?.is_staff
                ? <Dashboard />
                : <Navigate to="/" />
            }
          />

          <Route
            path="/about"
            element={
              <Text title="About us">
                DD-Mart’s brings everyday shopping and restaurant food to your door, with cash on delivery.
              </Text>
            }
          />

          <Route
            path="/contact"
            element={
              <Text title="Contact us">
                Add your store’s phone number, email and address here.
              </Text>
            }
          />

          <Route
            path="*"
            element={
              <Text title="Page not found">
                Check the address or go back to the home page.
              </Text>
            }
          />
        </Routes>
      </main>

      {pathname !== "/welcome" && (
        <BottomNav
          count={count}
          detail={/^\/products\/\d/.test(pathname)}
        />
      )}

      <footer className="text-center py-4 d-none d-md-block">
        <Link to="/about">About us</Link> |{" "}
        <Link to="/contact">Contact us</Link>
        <br />
        DD-Mart’s
      </footer>

      {msg && (
        <div className="toastbox" role="status">
          {msg}
        </div>
      )}
    </Ctx.Provider>
  );
}


createRoot(document.getElementById("root")).render(
  <GoogleOAuthProvider
    clientId={import.meta.env.VITE_GOOGLE_CLIENT_ID}
  >
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </GoogleOAuthProvider>
);
