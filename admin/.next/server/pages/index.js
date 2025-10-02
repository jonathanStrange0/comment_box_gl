"use strict";
(() => {
var exports = {};
exports.id = 405;
exports.ids = [405];
exports.modules = {

/***/ 2935:
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

// ESM COMPAT FLAG
__webpack_require__.r(__webpack_exports__);

// EXPORTS
__webpack_require__.d(__webpack_exports__, {
  "default": () => (/* binding */ Index),
  "getServerSideProps": () => (/* binding */ getServerSideProps)
});

// EXTERNAL MODULE: external "react/jsx-runtime"
var jsx_runtime_ = __webpack_require__(997);
// EXTERNAL MODULE: external "react"
var external_react_ = __webpack_require__(6689);
// EXTERNAL MODULE: external "@mui/material/Container"
var Container_ = __webpack_require__(4475);
var Container_default = /*#__PURE__*/__webpack_require__.n(Container_);
// EXTERNAL MODULE: external "@mui/material/Typography"
var Typography_ = __webpack_require__(7163);
var Typography_default = /*#__PURE__*/__webpack_require__.n(Typography_);
// EXTERNAL MODULE: external "@mui/material/Box"
var Box_ = __webpack_require__(19);
var Box_default = /*#__PURE__*/__webpack_require__.n(Box_);
// EXTERNAL MODULE: ./src/ProTip.js
var ProTip = __webpack_require__(9856);
// EXTERNAL MODULE: ./src/Link.js
var Link = __webpack_require__(3086);
// EXTERNAL MODULE: ./src/Copyright.js
var Copyright = __webpack_require__(5730);
;// CONCATENATED MODULE: ./src/components/AddToSlackButton.js


const AddToSlackButton = ({ state  })=>{
    const redirect_url = `https://slack.com/oauth/v2/authorize?scope=${process.env.NEXT_PUBLIC_SLACK_BOT_SCOPES}&user_scope=${process.env.NEXT_PUBLIC_SLACK_USER_SCOPES}&redirect_uri=${process.env.NEXT_PUBLIC_SLACK_REDIRECT_URL}&client_id=${process.env.NEXT_PUBLIC_SLACK_CLIENT_ID}&state=${state}`;
    return /*#__PURE__*/ jsx_runtime_.jsx("div", {
        children: /*#__PURE__*/ (0,jsx_runtime_.jsxs)("a", {
            href: redirect_url,
            style: {
                alignItems: "center",
                color: "#000",
                backgroundColor: "#fff",
                border: "1px solid #ddd",
                borderRadius: "4px",
                display: "inline-flex",
                fontFamily: "Lato sans-serif",
                // sans-serif,
                fontSize: "16px",
                fontWeight: 600,
                height: "48px",
                justifyContent: "center",
                textDecoration: "none",
                width: "236px"
            },
            children: [
                /*#__PURE__*/ (0,jsx_runtime_.jsxs)("svg", {
                    xmlns: "http://www.w3.org/2000/svg",
                    style: {
                        height: "20px",
                        width: "20px",
                        marginRight: "12px"
                    },
                    viewBox: "0 0 122.8 122.8",
                    children: [
                        /*#__PURE__*/ jsx_runtime_.jsx("path", {
                            d: "M25.8 77.6c0 7.1-5.8 12.9-12.9 12.9S0 84.7 0 77.6s5.8-12.9 12.9-12.9h12.9v12.9zm6.5 0c0-7.1 5.8-12.9 12.9-12.9s12.9 5.8 12.9 12.9v32.3c0 7.1-5.8 12.9-12.9 12.9s-12.9-5.8-12.9-12.9V77.6z",
                            fill: "#e01e5a"
                        }),
                        /*#__PURE__*/ jsx_runtime_.jsx("path", {
                            d: "M45.2 25.8c-7.1 0-12.9-5.8-12.9-12.9S38.1 0 45.2 0s12.9 5.8 12.9 12.9v12.9H45.2zm0 6.5c7.1 0 12.9 5.8 12.9 12.9s-5.8 12.9-12.9 12.9H12.9C5.8 58.1 0 52.3 0 45.2s5.8-12.9 12.9-12.9h32.3z",
                            fill: "#36c5f0"
                        }),
                        /*#__PURE__*/ jsx_runtime_.jsx("path", {
                            d: "M97 45.2c0-7.1 5.8-12.9 12.9-12.9s12.9 5.8 12.9 12.9-5.8 12.9-12.9 12.9H97V45.2zm-6.5 0c0 7.1-5.8 12.9-12.9 12.9s-12.9-5.8-12.9-12.9V12.9C64.7 5.8 70.5 0 77.6 0s12.9 5.8 12.9 12.9v32.3z",
                            fill: "#2eb67d"
                        }),
                        /*#__PURE__*/ jsx_runtime_.jsx("path", {
                            d: "M77.6 97c7.1 0 12.9 5.8 12.9 12.9s-5.8 12.9-12.9 12.9-12.9-5.8-12.9-12.9V97h12.9zm0-6.5c-7.1 0-12.9-5.8-12.9-12.9s5.8-12.9 12.9-12.9h32.3c7.1 0 12.9 5.8 12.9 12.9s-5.8 12.9-12.9 12.9H77.6z",
                            fill: "#ecb22e"
                        })
                    ]
                }),
                "Add to Slack"
            ]
        })
    });
};
/* harmony default export */ const components_AddToSlackButton = (AddToSlackButton);

;// CONCATENATED MODULE: external "@mui/material"
const material_namespaceObject = require("@mui/material");
// EXTERNAL MODULE: external "next-auth/react"
var react_ = __webpack_require__(1649);
;// CONCATENATED MODULE: external "@prisma/client"
const client_namespaceObject = require("@prisma/client");
;// CONCATENATED MODULE: ./pages/index.js














const prisma = new client_namespaceObject.PrismaClient();
function Index({ authedUser , slackUser  }) {
    const [showModal, setShowModal] = external_react_.useState(false);
    const { data: session , status  } = (0,react_.useSession)();
    const user = session?.user;
    console.log("User:", user);
    console.log("authedUser", authedUser);
    console.log("NEXT_PUBLIC_NGROK_HOST", "https://fed7-67-246-250-119.ngrok.io");
    const signInWithGoogle = ()=>{
        // setDisabled(true);
        // Perform sign in
        (0,react_.signIn)("google", {
            callbackUrl: `${"https://fed7-67-246-250-119.ngrok.io"}/api/auth/callback/google`
        });
    };
    return /*#__PURE__*/ jsx_runtime_.jsx((Container_default()), {
        maxWidth: "sm",
        children: /*#__PURE__*/ (0,jsx_runtime_.jsxs)((Box_default()), {
            sx: {
                my: 4
            },
            children: [
                /*#__PURE__*/ jsx_runtime_.jsx((Typography_default()), {
                    variant: "h4",
                    component: "h1",
                    gutterBottom: true,
                    children: "Comment Box POC"
                }),
                /*#__PURE__*/ jsx_runtime_.jsx(Link/* default */.C, {
                    href: "/about",
                    color: "secondary",
                    children: "Go to the about page"
                }),
                session ? /*#__PURE__*/ jsx_runtime_.jsx(material_namespaceObject.Button, {
                    onClick: ()=>(0,react_.signOut)({
                            callbackUrl: "https://fed7-67-246-250-119.ngrok.io"
                        }),
                    children: "SignOut"
                }) : /*#__PURE__*/ jsx_runtime_.jsx(material_namespaceObject.Button, {
                    onClick: signInWithGoogle,
                    children: "Login"
                }),
                session && (slackUser ? /*#__PURE__*/ jsx_runtime_.jsx("p", {
                    children: "Slack Connected successfully"
                }) : /*#__PURE__*/ jsx_runtime_.jsx(components_AddToSlackButton, {
                    state: authedUser?.id
                })),
                /*#__PURE__*/ jsx_runtime_.jsx("p", {
                    children: "testing hot reload again"
                }),
                /*#__PURE__*/ jsx_runtime_.jsx(Copyright/* default */.Z, {})
            ]
        })
    });
};
async function getServerSideProps(context) {
    const session = await (0,react_.getSession)(context);
    // if (!session) {
    //   return {
    //     redirect: {
    //       destination: "/",
    //       permanent: false,
    //     },
    //   };
    // }
    const authedUser = session && await prisma.user.findUnique({
        where: {
            email: session.user.email
        }
    });
    const slackUser = authedUser ? await prisma.slackUser.findUnique({
        where: {
            userId: authedUser.id
        }
    }) : null;
    console.log("server props authed user", authedUser);
    return {
        props: {
            authedUser: JSON.parse(JSON.stringify(authedUser)),
            slackUser: slackUser && slackUser.slackUserId
        }
    };
}


/***/ }),

/***/ 19:
/***/ ((module) => {

module.exports = require("@mui/material/Box");

/***/ }),

/***/ 4475:
/***/ ((module) => {

module.exports = require("@mui/material/Container");

/***/ }),

/***/ 5246:
/***/ ((module) => {

module.exports = require("@mui/material/Link");

/***/ }),

/***/ 8356:
/***/ ((module) => {

module.exports = require("@mui/material/SvgIcon");

/***/ }),

/***/ 7163:
/***/ ((module) => {

module.exports = require("@mui/material/Typography");

/***/ }),

/***/ 8442:
/***/ ((module) => {

module.exports = require("@mui/material/styles");

/***/ }),

/***/ 8103:
/***/ ((module) => {

module.exports = require("clsx");

/***/ }),

/***/ 1649:
/***/ ((module) => {

module.exports = require("next-auth/react");

/***/ }),

/***/ 3280:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/app-router-context.js");

/***/ }),

/***/ 2796:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/head-manager-context.js");

/***/ }),

/***/ 4014:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/i18n/normalize-locale-path.js");

/***/ }),

/***/ 8524:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/is-plain-object.js");

/***/ }),

/***/ 8020:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/mitt.js");

/***/ }),

/***/ 4406:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/page-path/denormalize-page-path.js");

/***/ }),

/***/ 4964:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router-context.js");

/***/ }),

/***/ 1751:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/add-path-prefix.js");

/***/ }),

/***/ 6220:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/compare-states.js");

/***/ }),

/***/ 299:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/format-next-pathname-info.js");

/***/ }),

/***/ 3938:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/format-url.js");

/***/ }),

/***/ 9565:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/get-asset-path-from-route.js");

/***/ }),

/***/ 5789:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/get-next-pathname-info.js");

/***/ }),

/***/ 1428:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/is-dynamic.js");

/***/ }),

/***/ 8854:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/parse-path.js");

/***/ }),

/***/ 1292:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/parse-relative-url.js");

/***/ }),

/***/ 4567:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/path-has-prefix.js");

/***/ }),

/***/ 979:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/querystring.js");

/***/ }),

/***/ 3297:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/remove-trailing-slash.js");

/***/ }),

/***/ 6052:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/resolve-rewrites.js");

/***/ }),

/***/ 4226:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/route-matcher.js");

/***/ }),

/***/ 5052:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/router/utils/route-regex.js");

/***/ }),

/***/ 9232:
/***/ ((module) => {

module.exports = require("next/dist/shared/lib/utils.js");

/***/ }),

/***/ 1853:
/***/ ((module) => {

module.exports = require("next/router");

/***/ }),

/***/ 580:
/***/ ((module) => {

module.exports = require("prop-types");

/***/ }),

/***/ 6689:
/***/ ((module) => {

module.exports = require("react");

/***/ }),

/***/ 997:
/***/ ((module) => {

module.exports = require("react/jsx-runtime");

/***/ })

};
;

// load runtime
var __webpack_require__ = require("../webpack-runtime.js");
__webpack_require__.C(exports);
var __webpack_exec__ = (moduleId) => (__webpack_require__(__webpack_require__.s = moduleId))
var __webpack_exports__ = __webpack_require__.X(0, [952,664,600], () => (__webpack_exec__(2935)));
module.exports = __webpack_exports__;

})();