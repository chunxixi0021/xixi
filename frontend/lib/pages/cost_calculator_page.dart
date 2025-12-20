import 'package:flutter/material.dart';

class CostCalculatorPage extends StatefulWidget {
  @override
  _CostCalculatorPageState createState() => _CostCalculatorPageState();
}

class _CostCalculatorPageState extends State<CostCalculatorPage> {
  String _petType = 'dog'; // dog or cat
  int _age = 1;
  double _weight = 10.0;
  String _foodType = 'standard'; // standard, premium, organic
  bool _medicalInsurance = false;
  bool _regularGrooming = false;
  bool _trainingClasses = false;
  bool _boardingServices = false;
  
  // 成本参数
  Map<String, Map<String, double>> _costParams = {
    'dog': {
      'food_standard': 100.0,
      'food_premium': 150.0,
      'food_organic': 200.0,
      'medical_basic': 50.0,
      'medical_insurance': 100.0,
      'grooming': 80.0,
      'training': 120.0,
      'boarding': 150.0,
    },
    'cat': {
      'food_standard': 80.0,
      'food_premium': 120.0,
      'food_organic': 160.0,
      'medical_basic': 40.0,
      'medical_insurance': 80.0,
      'grooming': 60.0,
      'training': 100.0,
      'boarding': 120.0,
    },
  };
  
  double calculateMonthlyCost() {
    double cost = 0.0;
    
    // 食物成本
    cost += _costParams[_petType]!['food_$_foodType']!;
    
    // 医疗成本
    cost += _costParams[_petType]!['medical_basic']!;
    if (_medicalInsurance) {
      cost += _costParams[_petType]!['medical_insurance']!;
    }
    
    // 美容成本
    if (_regularGrooming) {
      cost += _costParams[_petType]!['grooming']!;
    }
    
    // 训练成本
    if (_trainingClasses) {
      cost += _costParams[_petType]!['training']!;
    }
    
    // 寄养成本
    if (_boardingServices) {
      cost += _costParams[_petType]!['boarding']!;
    }
    
    return cost;
  }
  
  @override
  Widget build(BuildContext context) {
    double monthlyCost = calculateMonthlyCost();
    double annualCost = monthlyCost * 12;
    
    return Scaffold(
      body: SingleChildScrollView(
        padding: EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '宠物生活成本计算器',
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            SizedBox(height: 20),
            
            // 宠物类型
            Text('宠物类型', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            SizedBox(height: 10),
            Row(
              children: [
                Expanded(
                  child: RadioListTile(
                    title: Text('狗'),
                    value: 'dog',
                    groupValue: _petType,
                    onChanged: (value) {
                      setState(() {
                        _petType = value.toString();
                      });
                    },
                  ),
                ),
                Expanded(
                  child: RadioListTile(
                    title: Text('猫'),
                    value: 'cat',
                    groupValue: _petType,
                    onChanged: (value) {
                      setState(() {
                        _petType = value.toString();
                      });
                    },
                  ),
                ),
              ],
            ),
            
            SizedBox(height: 20),
            
            // 宠物年龄
            Text('宠物年龄 (岁)', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            Slider(
              value: _age.toDouble(),
              min: 0.0,
              max: 20.0,
              divisions: 40,
              label: '$_age岁',
              onChanged: (value) {
                setState(() {
                  _age = value.toInt();
                });
              },
            ),
            
            // 宠物体重
            Text('宠物体重 (公斤)', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            Slider(
              value: _weight,
              min: 0.1,
              max: 100.0,
              divisions: 198,
              label: '${_weight.toStringAsFixed(1)}公斤',
              onChanged: (value) {
                setState(() {
                  _weight = value;
                });
              },
            ),
            
            SizedBox(height: 20),
            
            // 食物类型
            Text('食物类型', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            SizedBox(height: 10),
            DropdownButtonFormField<String>(
              value: _foodType,
              decoration: InputDecoration(
                border: OutlineInputBorder(),
                contentPadding: EdgeInsets.symmetric(horizontal: 15, vertical: 10),
              ),
              items: [
                DropdownMenuItem(
                  value: 'standard',
                  child: Text('标准狗粮/猫粮'),
                ),
                DropdownMenuItem(
                  value: 'premium',
                  child: Text(' premium狗粮/猫粮'),
                ),
                DropdownMenuItem(
                  value: 'organic',
                  child: Text('有机狗粮/猫粮'),
                ),
              ],
              onChanged: (value) {
                setState(() {
                  _foodType = value!;
                });
              },
            ),
            
            SizedBox(height: 20),
            
            // 额外服务
            Text('额外服务', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            SizedBox(height: 10),
            CheckboxListTile(
              title: Text('医疗保险'),
              value: _medicalInsurance,
              onChanged: (value) {
                setState(() {
                  _medicalInsurance = value!;
                });
              },
            ),
            CheckboxListTile(
              title: Text('定期美容'),
              value: _regularGrooming,
              onChanged: (value) {
                setState(() {
                  _regularGrooming = value!;
                });
              },
            ),
            CheckboxListTile(
              title: Text('训练课程'),
              value: _trainingClasses,
              onChanged: (value) {
                setState(() {
                  _trainingClasses = value!;
                });
              },
            ),
            CheckboxListTile(
              title: Text('寄养服务'),
              value: _boardingServices,
              onChanged: (value) {
                setState(() {
                  _boardingServices = value!;
                });
              },
            ),
            
            SizedBox(height: 30),
            
            // 成本结果
            Card(
              elevation: 5,
              child: Padding(
                padding: EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '每月预计成本',
                      style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                    ),
                    SizedBox(height: 10),
                    Text(
                      '¥${monthlyCost.toStringAsFixed(2)}',
                      style: TextStyle(fontSize: 36, fontWeight: FontWeight.bold, color: Colors.amber),
                    ),
                    SizedBox(height: 20),
                    Text(
                      '每年预计成本',
                      style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                    ),
                    SizedBox(height: 10),
                    Text(
                      '¥${annualCost.toStringAsFixed(2)}',
                      style: TextStyle(fontSize: 36, fontWeight: FontWeight.bold, color: Colors.amber),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}