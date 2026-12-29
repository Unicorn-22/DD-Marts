
import React, { useState } from "react";
import {
  Link,
  useNavigate,
  useParams,
} from "react-router-dom";

import {
  Load,
  useApp,
  Icon,
  Art,
  Heart,
  Card,
  Logo,
} from "./core";

// Welcome Section
export function Welcome() {
  return (
    <section className="welcome">
      <div className="collage" aria-hidden="true">
        {[
          "c1",
          "dice",
          "c3",
          "spark",
          "c4",
          "c6",
          "c5",
          "ring",
          "c1",
        ].map((c, i) => (
          <div key={i} className={"c " + c}>
            {c === "dice" ? (
              <>
                <i />
                <i />
                <i />
                <i />
              </>
            ) : c === "spark" ? (
              "✦"
            ) : c === "ring" ? null : (
              <Art
                o={{
                  name: i % 2 ? "black" : "tee",
                }}
              />
            )}
          </div>
        ))}
      </div>

      <h1>
        Find your creative
        <br />
        spark of the fashion.
      </h1>

      <Link className="dark" to="/">
        Get Started
      </Link>
    </section>
  );
}

// Home Page
export function Home() {
  const go = useNavigate();

  const [term, setTerm] = useState("");
  const [low, setLow] = useState(false);

  const [city, setCity] = useState(
    localStorage.getItem("city") || "Chennai, India"
  );

  return (
    <>
      <div className="loc">
        <label>
          <small className="d-block">Location</small>

          ⌖{" "}
          <select
            className="border-0 bg-transparent"
            value={city}
            onChange={(e) => {
              setCity(e.target.value);
              localStorage.setItem("city", e.target.value);
            }}
          >
            {[
              "Chennai, India",
              "Madurai, India",
              "Trichy, India",
              "Coimbatore, India",
            ].map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </label>

        <Link
          to="/orders"
          className="bell"
          aria-label="Order updates"
        >
          <Icon n="bell" />
        </Link>
      </div>

      <form
        className="search"
        onSubmit={(e) => {
          e.preventDefault();

          go(
            "/products?search=" +
              encodeURIComponent(e.target.q.value)
          );
        }}
      >
        <Icon n="search" />

        <input
          name="q"
          placeholder="Search your cloths"
          aria-label="Search"
        />

        <Link to="/products" aria-label="All filters">
          ⌘
        </Link>
      </form>

      <div className="banner">
        <div className="blob" />

        <h2>NEW COLLECTIONS</h2>

        <p>
          <b>40</b>%
          <br />
          OFF
        </p>

        <Link to="/products?search=shirt">
          Shop Now
        </Link>
      </div>

      <div className="chips">
        {[
          ["All", ""],
          ["👟 Footwear", "shoes"],
          ["👕 T-Shirt", "t-shirt"],
          ["⌚ Watch", "watch"],
        ].map(([label, value]) => (
          <button
            key={label}
            className={term === value ? "on" : ""}
            onClick={() => setTerm(value)}
          >
            {label}
          </button>
        ))}

        <Link to="/restaurants">🍽 Food</Link>
      </div>

      <div className="head">
        <h2>Exclusives</h2>

        <button
          aria-label="Sort by price"
          aria-pressed={low}
          onClick={() => setLow(!low)}
        >
          <Icon n="sort" />
        </button>
      </div>

      <Load
        url={`/products/?search=${term}&sort=${low ? "low" : ""}`}
      >
        {(data) =>
          data.length ? (
            <div className="row g-2">
              {data.map((o) => (
                <div
                  className="col-6 col-md-4 col-lg-3"
                  key={o.id}
                >
                  <Card o={o} />
                </div>
              ))}
            </div>
          ) : (
            <p>No items in this category yet.</p>
          )
        }
      </Load>
    </>
  );
}

// Product Detail
function Detail({ p }) {
  const { add } = useApp();
  const go = useNavigate();

  const [size, setSize] = useState("L");
  const [color, setColor] = useState("Navy");
  const [more, setMore] = useState(false);

  const colors = {
    Navy: "#1f2a48",
    Blue: "#1d7fc4",
    Sky: "#b9dcea",
    Tan: "#d9a878",
  };

  const wear = p.category_name === "Fashion";

  const opts = wear ? { size, color } : {};

  return (
    <section className="detail">
      <header>
        <button aria-label="Back" onClick={() => go(-1)}>
          <Icon n="back" />
        </button>

        <b>Detail Product</b>

        <Heart id={p.id} />
      </header>

      <div className="shot">
        <Art o={p} />
      </div>

      <div>
        <div className="title">
          <div>
            <h1>{p.name}</h1>

            <small>
              by {p.brand}
              <br />
              <span className="stars">★</span>{" "}
              {p.rating}
            </small>
          </div>

          <div className="price">
            ₹{Math.round(p.final_price)}

            {p.discount_price && (
              <s>₹{Math.round(p.price)}</s>
            )}
          </div>
        </div>

        {wear && (
          <>
            <div className="opt">
              <b>Size</b>

              <div>
                {["S", "M", "L", "XL", "XXL"].map((s) => (
                  <button
                    key={s}
                    className={s === size ? "on" : ""}
                    aria-pressed={s === size}
                    onClick={() => setSize(s)}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>

            <div className="opt">
              <b>Color</b>

              <div>
                {Object.entries(colors).map(([name, value]) => (
                  <button
                    key={name}
                    className="dot"
                    aria-label={name}
                    aria-pressed={name === color}
                    style={{ background: value }}
                    onClick={() => setColor(name)}
                  >
                    {name === color ? "✓" : ""}
                  </button>
                ))}
              </div>
            </div>
          </>
        )}

        <h2 className="mt-3">Description</h2>

        <p className={more ? "mb-1" : "clamp mb-1"}>
          {p.description}
        </p>

        <button
          className="more"
          onClick={() => setMore(!more)}
        >
          {more ? "Read less" : "Read more"}
        </button>

        <div className="buy">
          <button
            className="line"
            disabled={!p.stock}
            onClick={() => add("product", p.id, opts)}
          >
            <Icon n="cart" />
            Add to cart
          </button>

          <button
            className="dark"
            disabled={!p.stock}
            onClick={async () => {
              if (await add("product", p.id, opts)) {
                go("/checkout/product");
              }
            }}
          >
            Buy Now
          </button>
        </div>
      </div>
    </section>
  );
}

// Product Page
export function Product() {
  const { id } = useParams();

  return (
    <Load url={`/products/${id}/`}>
      {(p) => <Detail key={p.id} p={p} />}
    </Load>
  );
}

// Bottom Navigation
export function BottomNav({ count, detail }) {
  const { pathname } = window.location;

  if (detail) return null;

  return (
    <nav className="bottom d-md-none">
      {[
        ["/", "home", "Home"],
        ["/products", "explore", "Explore"],
        ["/cart", "cart", "Cart"],
        ["/profile", "user", "Profile"],
      ].map(([to, icon, label]) => (
        <Link
          key={to}
          to={to}
          className={pathname === to ? "active" : ""}
        >
          <Icon n={icon} />

          <span>
            {label}
            {icon === "cart" && count > 0 && (
              <sup> {count}</sup>
            )}
          </span>
        </Link>
      ))}
    </nav>
  );
}
