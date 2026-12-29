
import React from "react";
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import ddmartLogo from "./assets/ddmart-logo.png";

// API Configuration
export const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    "http://127.0.0.1:8000/api",
});

// Attach authentication token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");

  if (
    token &&
    !["/login/", "/register/"].includes(config.url)
  ) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

// Handle authentication errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (
      error.response?.status === 401 &&
      localStorage.getItem("token")
    ) {
      localStorage.removeItem("token");
      location.href = "/login";
    }

    return Promise.reject(error);
  }
);

// Error message helper
export const errorText = (error) =>
  error.response?.data
    ? Object.values(error.response.data).flat().join(" ")
    : "Cannot reach the server.";

// Application Context
export const Ctx = createContext();

export const useApp = () => useContext(Ctx);

// Logo component
export function Logo({ className = "", width = 150 }) {
  return (
    <Link
      to="/"
      className={`ddmart-logo ${className}`}
      aria-label="DD-Mart Home"
    >
      <img
        src={ddmartLogo}
        alt="DD-Mart - Shop Smart"
        style={{
          width: `${width}px`,
          height: "auto",
          objectFit: "contain",
          display: "block",
        }}
      />
    </Link>
  );
}

// Fetch API data
export function useGet(url) {
  const [state, setState] = useState({});

  useEffect(() => {
    let live = true;

    setState({});

    api
      .get(url)
      .then((response) => {
        if (live) {
          setState({ data: response.data });
        }
      })
      .catch((error) => {
        if (live) {
          setState({ error: errorText(error) });
        }
      });

    return () => {
      live = false;
    };
  }, [url]);

  return state;
}

// Loading component
export function Load({ url, children }) {
  const { data, error } = useGet(url);

  if (error) {
    return (
      <p className="alert alert-danger">
        {error}
      </p>
    );
  }

  if (!data) {
    return (
      <div className="spinner-border m-5" />
    );
  }

  return children(data);
}

// Product image component
export const Pic = ({ o }) => {
  const imageUrl = o.image
    ? o.image.startsWith("http")
      ? o.image
      : `http://127.0.0.1:8000${o.image}`
    : null;

  return imageUrl ? (
    <img
      className="pic"
      src={imageUrl}
      alt={o.name}
    />
  ) : (
    <div className="pic" aria-hidden="true">
      {o.name?.[0] || "P"}
    </div>
  );
};

// SVG Icons
const P = {
  home: "M3 11l9-8 9 8v10h-6v-6H9v6H3z",
  explore:
    "M12 2a10 10 0 100 20 10 10 0 000-20zm4 6l-2 6-6 2 2-6z",
  cart:
    "M3 4h2l2.5 11h11L21 7H6M9 20h.01M17 20h.01",
  user:
    "M12 4a4 4 0 100 8 4 4 0 000-8zM4 21c0-8 16-8 16 0",
  search:
    "M11 4a7 7 0 100 14 7 7 0 000-14zm5 12l5 5",
  bell: "M6 17V10a6 6 0 0112 0v7l2 1H4zM10 21h4",
  heart: "M12 21C-6 9 6-2 12 7c6-9 18 2 0 14z",
  back: "M20 12H4m7-7l-7 7 7 7",
  pin:
    "M12 22s7-7 7-12a7 7 0 00-14 0c0 5 7 12 7 12zm0-14v4",
  sort:
    "M8 4v16m-4-4l4 4 4-4M16 20V4m-4 4l4-4 4 4",
};

export const Icon = ({ n, fill }) => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill={fill ? "currentColor" : "none"}
    stroke="currentColor"
    strokeWidth="1.8"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
  >
    <path d={P[n] || P.home} />
  </svg>
);

// Product artwork
export const Art = ({ o }) =>
  o.image ? (
    <img
      src={
        o.image.startsWith("http")
          ? o.image
          : `http://127.0.0.1:8000${o.image}`
      }
      alt={o.name}
    />
  ) : (
    <svg
      viewBox="0 0 100 100"
      role="img"
      aria-label={o.name}
    >
      <path
        d="M35 12L10 26l8 18 10-4v48h44V40l10 4 8-18-25-14c-4 10-26 10-30 0z"
        fill={
          /black/i.test(o.name)
            ? "#231815"
            : "#1f3550"
        }
      />
    </svg>
  );

// Wishlist button
export function Heart({ id }) {
  const read = () => {
    try {
      return JSON.parse(
        localStorage.getItem("wish")
      ) || [];
    } catch {
      return [];
    }
  };

  const [on, setOn] = useState(
    () => read().includes(id)
  );

  return (
    <button
      className={"heart" + (on ? " on" : "")}
      aria-pressed={on}
      aria-label="Wishlist"
      onClick={() => {
        const wishlist = read().filter(
          (item) => item !== id
        );

        if (!on) {
          wishlist.push(id);
        }

        localStorage.setItem(
          "wish",
          JSON.stringify(wishlist)
        );

        setOn(!on);
      }}
    >
      <Icon n="heart" fill />
    </button>
  );
}

// Product card
export function Card({ o }) {
  const { add } = useApp();
  const navigate = useNavigate();

  const isFashion =
    o.category_name === "Fashion";

  const buy = async (destination) => {
    if (isFashion) {
      return navigate("/products/" + o.id);
    }

    if (
      (await add("product", o.id)) &&
      destination
    ) {
      navigate(destination);
    }
  };

  return (
    <article className="pcard">
      <Link
        to={"/products/" + o.id}
        className="shot"
      >
        <Art o={o} />
      </Link>

      <Heart id={o.id} />

      <h3>{o.name}</h3>

      <div className="price">
        ₹{Math.round(o.final_price)}
        {o.discount_price && (
          <s>₹{Math.round(o.price)}</s>
        )}
      </div>

      <div
        className="stars"
        aria-label={`Rated ${o.rating}`}
      >
        {"★".repeat(
          Math.round(o.rating || 0)
        )}
      </div>

      <div className="acts">
        <button
          className="dark"
          disabled={!o.stock}
          onClick={() => buy("/cart")}
        >
          {o.stock ? "Buy now" : "Sold out"}
        </button>

        <button
          className="line"
          disabled={!o.stock}
          aria-label="Add to cart"
          onClick={() => buy()}
        >
          <Icon n="cart" />
        </button>
      </div>
    </article>
  );
}

// Product, food and restaurant grid
export function Grid({ url, type, limit }) {
  const { add } = useApp();

  return (
    <Load url={url}>
      {(data) => (
        <div className="row g-3 mb-4">
          {!data.length && (
            <p>
              Nothing found. Try another search
              or category.
            </p>
          )}

          {data.slice(0, limit).map((o) =>
            type === "products" ? (
              <div
                className="col-6 col-lg-3"
                key={o.id}
              >
                <Card o={o} />
              </div>
            ) : (
              <div
                className="col-12 col-sm-6 col-lg-3"
                key={o.id}
              >
                <div className="tile">
                  {type === "foods" ? (
                    <>
                      <Pic o={o} />
                      <h3 className="h5 mt-2">
                        {o.name}
                      </h3>
                    </>
                  ) : (
                    <Link
                      to={`/${type}/${o.id}`}
                    >
                      <Pic o={o} />
                      <h3 className="h5 mt-2">
                        {o.name}
                      </h3>
                    </Link>
                  )}

                  {type === "restaurants" ? (
                    <p>
                      {o.category_name}, rated{" "}
                      {o.rating}
                      <br />
                      {o.delivers
                        ? "Delivers"
                        : "No delivery right now"}
                    </p>
                  ) : (
                    <>
                      <p>
                        <b>
                          ₹{o.final_price ?? o.price}
                        </b>{" "}
                        {o.discount_price && (
                          <s>₹{o.price}</s>
                        )}{" "}
                        {type === "foods" &&
                          (o.veg
                            ? "🟢 Veg"
                            : "🔴 Non-veg")}
                      </p>

                      <button
                        className="btn btn-dd"
                        disabled={
                          o.stock === 0 ||
                          o.available === false
                        }
                        onClick={() =>
                          add(
                            type === "foods"
                              ? "food"
                              : "product",
                            o.id
                          )
                        }
                      >
                        {o.stock === 0 ||
                        o.available === false
                          ? "Unavailable"
                          : "Add to cart"}
                      </button>
                    </>
                  )}
                </div>
              </div>
            )
          )}
        </div>
      )}
    </Load>
  );
}
