import React from "react";
import Head from "next/head";
import "../styles/reading.css";

export default function App({ Component, pageProps }) {
  return (
    <>
      <Head>
        <title>Hafıza — Anlati Platformu</title>
        <meta
          name="description"
          content="Kayıtlar arasındaki bağlantıları keşfedin; önce özü okuyun, isterseniz detaya inin."
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
      </Head>
      <Component {...pageProps} />
    </>
  );
}
