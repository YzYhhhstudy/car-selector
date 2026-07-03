// 车型数据库
// 你可以手动添加/更新数据，或后续接入API
const carDatabase = [
    // ========== 混动车型（落地价≤10万）==========
    {
        name: "比亚迪秦PLUS DM-i",
        brand: "比亚迪",
        type: "hybrid",
        price: 89800,  // 落地价（元）
        fuelConsumption: 3.8,  // 亏电油耗 L/100km
        torsionStiffness: 40,  // 抗扭刚度 kN·m/°
        isTaxi: true,  // 是否为常见的士车型
        license: "C1",
        notes: "网约车/出租车热门车型"
    },
    {
        name: "比亚迪驱逐舰05 DM-i",
        brand: "比亚迪",
        type: "hybrid",
        price: 92800,
        fuelConsumption: 4.0,
        torsionStiffness: 38,
        isTaxi: true,
        license: "C1",
        notes: "秦PLUS姊妹车型"
    },
    {
        name: "长安启源A05",
        brand: "长安",
        type: "hybrid",
        price: 88800,
        fuelConsumption: 4.2,
        torsionStiffness: 36,
        isTaxi: true,
        license: "C1",
        notes: "性价比之选"
    },
    {
        name: "吉利帝豪L Hi·P",
        brand: "吉利",
        type: "hybrid",
        price: 95800,
        fuelConsumption: 4.5,
        torsionStiffness: 35,
        isTaxi: true,
        license: "C1",
        notes: "雷神混动系统"
    },
    {
        name: "五菱星光",
        brand: "五菱",
        type: "hybrid",
        price: 86800,
        fuelConsumption: 4.6,
        torsionStiffness: null,  // 未公开
        isTaxi: false,
        license: "C1",
        notes: "神州租车常用"
    },
    {
        name: "奇瑞风云A8",
        brand: "奇瑞",
        type: "hybrid",
        price: 94800,
        fuelConsumption: 4.3,
        torsionStiffness: 37,
        isTaxi: false,
        license: "C1",
        notes: "鲲鹏超能混动"
    },
    {
        name: "东风风神L7",
        brand: "东风",
        type: "hybrid",
        price: 99800,
        fuelConsumption: 4.4,
        torsionStiffness: null,
        isTaxi: false,
        license: "C1",
        notes: "马赫混动"
    },

    // ========== 纯油车型（落地价≤7万）==========
    {
        name: "比亚迪秦燃油版",
        brand: "比亚迪",
        type: "fuel",
        price: 68800,
        fuelConsumption: 5.9,
        torsionStiffness: 38,
        isTaxi: true,
        license: "C1",
        notes: "入门级家轿"
    },
    {
        name: "吉利帝豪",
        brand: "吉利",
        type: "fuel",
        price: 65800,
        fuelConsumption: 5.8,
        torsionStiffness: 34,
        isTaxi: true,
        license: "C1",
        notes: "国民家轿"
    },
    {
        name: "长安逸动PLUS",
        brand: "长安",
        type: "fuel",
        price: 66800,
        fuelConsumption: 5.7,
        torsionStiffness: 35,
        isTaxi: true,
        license: "C1",
        notes: "蓝鲸动力"
    },
    {
        name: "荣威i5",
        brand: "荣威",
        type: "fuel",
        price: 58800,
        fuelConsumption: 5.6,
        torsionStiffness: null,
        isTaxi: true,
        license: "C1",
        notes: "上汽出品"
    },
    {
        name: "艾瑞泽5",
        brand: "奇瑞",
        type: "fuel",
        price: 55800,
        fuelConsumption: 5.8,
        torsionStiffness: 33,
        isTaxi: true,
        license: "C1",
        notes: "奇瑞经典"
    },
    {
        name: "北京U5 PLUS",
        brand: "北京汽车",
        type: "fuel",
        price: 59800,
        fuelConsumption: 5.9,
        torsionStiffness: null,
        isTaxi: false,
        license: "C1",
        notes: "空间大"
    },
    {
        name: "捷达VA3",
        brand: "捷达",
        type: "fuel",
        price: 62800,
        fuelConsumption: 5.5,
        torsionStiffness: 36,
        isTaxi: true,
        license: "C1",
        notes: "大众品质"
    }
];
