/* Ảnh món của Concept D: tác giả, giấy phép và trang gốc. Món không có trong danh sách này thì hiện đĩa trống.
   Mọi ảnh đã được cắt vuông, thu nhỏ và chỉnh sáng, màu. Giấy phép đọc tại trang gốc ngày 24/12/2026. */
(function () {
  "use strict";
  var CC0 = ["CC0", "https://creativecommons.org/publicdomain/zero/1.0/"], PD = ["Phạm vi công cộng", ""], BY2 = ["CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/"], BY4 = ["CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"];
  var WP = "https://wordpress.org/photos/photo/", CM = "https://commons.wikimedia.org/wiki/File:", FL = "https://www.flickr.com/photos/";
  function p(by, licence, url) { return { by: by, licence: licence[0], licenceUrl: licence[1], url: url }; }
  window.SBO.PHOTOS = {
    "tom-su": p("Vishnu Chandra", CC0, WP + "9669f70ef5/"),
    "ghe": p("Jeffrey Paul", CC0, WP + "2656622dea/"),
    "cua": p("Gary Stevens (Gary Soup)", BY2, FL + "87117631@N00/20835458410"),
    "hau": p("Fumikas Sagisavas", CC0, CM + "Freshippo_garlic_oysters.jpg"),
    "oc-huong": p("Pierre André Leclercq", BY4, CM + "Beijing_Wangfujing.-_Market_of_seafood_and_snails_cooked_in_the_Chinese_style.jpg"),
    "ngao": p("morning_rumtea (Nha Le Hoan)", BY2, FL + "19709871@N00/3032559724"),
    "muc": p("whologwhy", BY2, FL + "60417477@N00/4997841338"),
    "ca-hoi": p("Wilfredo Rodríguez (Wilfredor)", CC0, CM + "Salmon_and_tuna_sashimi_garnished_with_parsley_at_a_Japanese_restaurant,_S%C3%A3o_Paulo.jpg"),
    "ca-ngu": p("Benoît Prieur", CC0, CM + "Tataki_de_thon_chez_Mika_Sushi_(Lyon).jpg"),
    "suon-heo": p("Fumikas Sagisavas", CC0, CM + "Freshippo_honey-grilled_pork_ribs.jpg"),
    "ba-chi-bo": p("J. Samuel Burner", BY2, CM + "Raw_beef_slices.jpg"),
    "ba-chi-heo": p("Andy Li", CC0, CM + "Crispy_Pork_-_Good_Friends_2023-09-06.jpg"),
    "canh-ga": p("Manoj Gyawali", CC0, WP + "2646a1d27f/"),
    "uc-ga": p("Surendra Shrestha", CC0, WP + "872679b30b/"),
    "rau-muong": p("Heru Irawan", CC0, WP + "93165ac8d1/"),
    "rau-cu": p("Jadi", BY2, CM + "Having_some_boiled_vegetables_sith_salt._(5374992293).jpg"),
    "nam-kim-cham": p("Wendell Smith", BY2, CM + "Albino_enokitake_mushrooms_(10843680863).jpg"),
    "cai-thao": p("Forest and Kim Starr", ["CC BY 3.0 US", "https://creativecommons.org/licenses/by/3.0/us/"], CM + "Starr-070730-7855-Brassica_rapa-Napa_cabbage-Foodland_Pukalani-Maui_(24890474225).jpg"),
    "mi-xao": p("Dilip Modhavadiya", CC0, WP + "9146ac0f5e/"),
    "ha-cao": p("LAUSP Leuwm GFEZA", CC0, CM + "HK_TKO_寶琳_Po_Lam_MCP_新都城中心_Metro_City_Plaza_mall_One_shop_海港酒家_Victoria_Harbour_Seafood_Restaurant_點心_dim_sum_white_Shrimp_dumpling_蝦餃_Har_gow_January_2024_R12S_01.jpg"),
    "banh-bao": p("Eat me, I'm an azuki", PD, CM + "Creamy_custard_bun.jpg"),
    "banh-flan": p("Swetha B Chandran", CC0, WP + "4616ac6295/"),
    "dua-hau": p("auksainis", CC0, WP + "76a2145798/"),
    "kem": p("Tremi Dkhar", CC0, WP + "97963297b5/")
  };
})();
